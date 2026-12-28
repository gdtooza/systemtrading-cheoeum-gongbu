# Chapter 6 절 06 — 눌림 전략 엔진
# 프롬프트:
#  ① "눌림 전략 엔진의 run_strategy(토큰) 함수 짜줘. 현재가가 7일 이평선까지 내려오면 매수, 매수가 대비 4% 오르면 익절 시작,
#     5% 내리면 손절. watchlist.csv의 매수상태로 중복 매수 방지. 매매마다 trade_log.csv에 기록.
#     get_token, get_price, get_holdings, order 모듈을 import해서 써줘. 파일명은 strategy_pullback.py로 저장해줘."
#  ② "앞서 만든 strategy_pullback.py를 수정해줘. 코드 안에 하드코딩된 이평선 기간과 익절/손절률을 제거하고,
#     watchlist.csv에서 종목별로 읽어와서 적용하도록 바꿔줘."
#  ③ "…종목별 투입 금액(비중)도 watchlist.csv에서 읽어… 계좌 안전장치는 config.py에 선택 옵션으로 분리해줘."
#  Ch9 절 04: "매수 주문 성공하면 텔레그램으로 종목명, 수량, 가격, 전략명 알림 보내는 코드 추가해줘."
#  Ch8 절 02: "오늘 실현손익이 시드의 -2%에 도달하면 신규 매수를 중단하고, 텔레그램으로 알림 보낸 뒤 전략 루프를 종료하는 코드 추가해줘."
#
# 저장소의 엔진은 주문하지 않는다. 흐름: 데이터 수집 → 조건 확인 → 로그. (Chapter 6 절 02)
# 조건에 닿으면 trading.log에 한 줄 적는다. 같은 종목의 같은 조건은 하루 한 번만 적는다.
# 관심종목의 매수상태·매도상태와 매매 기록(trade_log.csv)은 바꾸지 않는다. 당신이 직접 고친다.
#
# 매수 기준선은 이 파일의 매수_기준선() 하나로만 계산한다. 매수 타점·지표 차트·시세 화면도 이 함수를 부른다.
import json
import logging
import re
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

import config
import running
from disclaimer import 엔진안내
from get_holdings import get_holdings
from get_price import get_daily, get_quote
from get_token import get_token
from notify import send_message

HERE = Path(__file__).resolve().parent
WATCHLIST = HERE / "watchlist.csv"
손실한도_기록 = HERE / "state" / "daily_loss.json"   # 오늘 일일 손실 한도에 닿았는지 (프로그램을 다시 켜도 기억한다)
조건_기록 = HERE / "state" / "conditions.json"       # 오늘 이미 로그에 적은 조건
log = logging.getLogger("trading")


# ───────────────────────── 관심종목 칸
이평선, 엔벨롭하단 = "이평선", "엔벨롭 하단"            # '매수기준' 칸에 들어가는 두 가지 값
관심종목_칸 = ["종목코드", "종목명", "매수기준", "기간", "엔벨롭폭",
          "목표수익률", "손절률", "투입금액", "매수상태", "매도상태"]
# 새 종목은 숫자 칸을 비워 둔다. 숫자는 당신이 정한다. (예시는 watchlist_example.csv)
새종목 = {"매수기준": 이평선, "기간": None, "엔벨롭폭": None, "목표수익률": None, "손절률": None,
       "투입금액": None, "매수상태": "대기", "매도상태": "대기"}
기준_칸 = ("매수기준", "기간", "엔벨롭폭")              # 매수 기준선을 계산할 때 필요한 칸
숫자칸_이름 = {"기간": "기간(일)", "엔벨롭폭": "엔벨롭 폭(%)", "목표수익률": "목표수익률(%)", "손절률": "손절률(%)", "투입금액": "투입금액(원)"}


def 빈칸(row, 볼칸=None) -> list[str]:
    """아직 넣지 않은 칸 이름. 하나라도 있으면 그 종목은 계산하지 않는다. 엔벨롭 폭은 '엔벨롭 하단'일 때만 본다."""
    빠짐 = []
    for 칸 in 볼칸 or ("매수기준", *숫자칸_이름):
        if 칸 == "매수기준":
            if row.get(칸) not in (이평선, 엔벨롭하단):
                빠짐.append(칸)
        elif pd.isna(row.get(칸)) and (칸 != "엔벨롭폭" or row.get("매수기준") == 엔벨롭하단):
            빠짐.append(숫자칸_이름[칸])
    return 빠짐


def 빈칸_안내(wl: pd.DataFrame, 볼칸=None) -> list[str]:
    """종목마다 무엇을 넣어야 하는지 한 줄씩. 빈 칸이 없는 종목은 뺀다."""
    return [f"{r['종목명']}: {', '.join(빠짐)}을(를) 넣어야 계산한다." for _, r in wl.iterrows() if (빠짐 := 빈칸(r, 볼칸))]


def _옛_기준(row) -> tuple:
    """옛 칸(매수조건·단기이평)을 새 칸(매수기준, 기간, 엔벨롭폭)으로. 옛 엔진이 실제로 쓰던 값을 따른다."""
    조건 = str(row.get("매수조건"))
    if 조건 == "엔벨롭하단":
        return 엔벨롭하단, 20, 20
    단기 = pd.to_numeric(row.get("단기이평"), errors="coerce")       # 단기이평이 있으면 이름보다 먼저 썼다
    이름속_숫자 = re.search(r"(\d+)일선", 조건)
    기간 = int(단기) if pd.notna(단기) else int(이름속_숫자.group(1)) if 이름속_숫자 else None
    return 이평선, 기간, None


def 새칸으로(df: pd.DataFrame) -> pd.DataFrame:
    """옛 watchlist.csv(매수조건·단기이평·장기이평)도 새 칸으로 바꿔 돌려준다. 숫자 칸은 숫자로 맞춘다."""
    df = df.copy()
    if "매수기준" not in df.columns and "매수조건" in df.columns:
        새 = [_옛_기준(r) for _, r in df.iterrows()]
        for i, 칸 in enumerate(["매수기준", "기간", "엔벨롭폭"]):
            df[칸] = [x[i] for x in 새]
    df = df.drop(columns=["매수조건", "단기이평", "장기이평"], errors="ignore")
    for 칸 in ("매수기준", *숫자칸_이름):                    # 없는 칸은 빈칸으로 만든다 (5장 파일에는 투입금액이 없다)
        if 칸 not in df.columns:
            df[칸] = None
    for 칸 in 숫자칸_이름:
        df[칸] = pd.to_numeric(df[칸], errors="coerce").astype(float)
    df["매수기준"] = df["매수기준"].astype(object)
    앞 = [칸 for 칸 in 관심종목_칸 if 칸 in df.columns]
    return df[앞 + [칸 for 칸 in df.columns if 칸 not in 앞]]


def 기준_이름(row) -> str:
    """세 칸을 합쳐 읽기 쉽게: '20일선', '엔벨롭 하단 (20일선 -20%)'"""
    기간, 폭 = row.get("기간"), row.get("엔벨롭폭")
    if row.get("매수기준") == 이평선 and pd.notna(기간):
        return f"{기간:g}일선"
    if row.get("매수기준") == 엔벨롭하단 and pd.notna(기간) and pd.notna(폭):
        return f"엔벨롭 하단 ({기간:g}일선 -{폭:g}%)"
    return f"{row.get('매수기준')} (빈칸 있음)" if row.get("매수기준") in (이평선, 엔벨롭하단) else "매수기준 없음"


# ───────────────────────── 파일 읽고 쓰기
def load_watchlist() -> pd.DataFrame:
    return 새칸으로(pd.read_csv(WATCHLIST, dtype={"종목코드": str}))


def save_watchlist(df: pd.DataFrame):
    df = df.copy()
    for 칸 in df.select_dtypes("number").columns:          # 20.0이 아니라 20으로 적는다
        값 = [None if pd.isna(v) else int(v) if float(v).is_integer() else v for v in df[칸]]
        df[칸] = pd.Series(값, index=df.index, dtype=object)
    df.to_csv(WATCHLIST, index=False, encoding="utf-8-sig")


# ───────────────────────── 판단 (숫자만 받는 순수 함수 — 테스트하기 쉽다)
def buy_line(row, closes: pd.Series) -> float | None:
    """종가들로 매수 기준선을 계산한다. 칸이 비었거나 종가가 기간보다 적으면 None(계산하지 않는다)."""
    기간, 폭 = row.get("기간"), row.get("엔벨롭폭")
    if pd.isna(기간) or 기간 < 1 or len(closes) < 기간:
        return None
    평균 = float(closes.tail(int(기간)).mean())
    if row.get("매수기준") == 이평선:
        return 평균
    if row.get("매수기준") == 엔벨롭하단 and pd.notna(폭) and 0 < 폭 < 100:
        return 평균 * (1 - 폭 / 100)
    return None


def 끝난_날만(일봉: pd.DataFrame, 지금: datetime | None = None) -> pd.DataFrame:
    """종가가 정해진 날의 일봉만 남긴다. 장이 끝나기 전에는 오늘 봉을 빼고, 끝난 뒤에는 오늘까지 넣는다(내일의 기준선)."""
    if 일봉.empty:
        return 일봉
    지금 = 지금 or datetime.now()
    장끝남 = 지금.strftime("%H:%M") >= config.CLOSE_FIXED
    끝 = 지금.date() + timedelta(days=1 if 장끝남 else 0)
    return 일봉[일봉["date"].dt.date < 끝]


def 매수_기준선(row, 일봉: pd.DataFrame, 지금: datetime | None = None) -> float | None:
    """엔진과 모든 화면이 함께 쓰는 매수 기준선. 일봉은 date·close 칸이 있는 표."""
    if 일봉.empty:
        return None
    return buy_line(row, 끝난_날만(일봉, 지금)["close"].astype(float))


def 필요한_일수(row) -> int:
    """기준선을 계산하려고 받을 일봉 개수. 오늘 봉을 빼도 모자라지 않게 넉넉히 받는다."""
    기간 = row.get("기간")
    return max(60, int(기간) + 10) if pd.notna(기간) else 60


def should_buy(price: float, line: float, band: float = config.MA_TOUCH_BAND) -> bool:
    """매수 조건: 기준선보다 1%(MA_TOUCH_BAND) 위 가격까지. 그 아래면 얼마든 닿은 것으로 본다."""
    return line is not None and price <= line * (1 + band)


def exit_reason(price: float, avg_price: float, take_pct: float, stop_pct: float) -> str | None:
    r = price / avg_price - 1
    if r >= take_pct / 100:
        return "익절"
    if r <= -stop_pct / 100:
        return "손절"
    return None


# ───────────────────────── 하루 준비
def prepare_lines(wl: pd.DataFrame, 이미: dict | None = None) -> dict:
    """종목마다 오늘의 매수 기준선을 계산해 둔다. {종목코드: (기준 이름, 기준선)}
    이미 계산한 종목은 건너뛰고, 새로 넣었거나 매수기준을 바꾼 종목만 다시 계산한다."""
    lines = dict(이미 or {})
    for _, row in wl.iterrows():
        if 빈칸(row):                                    # 빈 칸이 있으면 계산하지 않는다
            continue
        code, 기준 = row["종목코드"], 기준_이름(row)
        if code in lines and lines[code][0] == 기준:
            continue
        lines.pop(code, None)
        d = get_daily(code, 필요한_일수(row))
        if d.empty:                                      # 일봉을 못 받았다. 다음 바퀴에 다시 받는다
            continue
        line = 매수_기준선(row, d)
        if line is None:
            log.warning(f"{row['종목명']}: 매수 기준선을 못 구했다({기준}, 일봉 {len(d)}개). 오늘은 매수 조건을 보지 않는다.")
        lines[code] = (기준, line)
    return lines


def now_hm() -> str:
    return datetime.now().strftime("%H:%M")


# ───────────────────────── 일일 손실 한도 (선택)
def 손실한도_닿음(실현손익: float, 전략명: str) -> bool:
    """
    오늘 실현손익이 한도에 닿았으면 True. 부르는 쪽은 매수 조건만 멈추고, 손절과 익절 조건은 계속 본다.
    한 번 닿으면 그 뒤에 손익이 나아져도 그날은 True다. 알림은 하루 한 번만 보낸다.
    """
    한도 = config.DAILY_LOSS_LIMIT_PCT
    if 한도 is None:
        return False
    오늘 = date.today().isoformat()
    try:
        기록 = json.loads(손실한도_기록.read_text(encoding="utf-8"))
        오늘_닿음 = 기록["날짜"] == 오늘
        이미_멈춤 = 오늘_닿음 and 기록["한도"] == 한도        # 한도를 바꾸고 다시 켰으면 새 한도로 다시 본다
    except (OSError, ValueError, KeyError, TypeError):
        오늘_닿음 = 이미_멈춤 = False
    if 이미_멈춤:
        return True
    if 실현손익 > config.SEED * 한도 / 100:
        return False
    손실한도_기록.parent.mkdir(exist_ok=True)
    손실한도_기록.write_text(json.dumps({"날짜": 오늘, "한도": 한도}, ensure_ascii=False), encoding="utf-8")
    안내 = (f"[{전략명}] 일일 손실 한도 도달 (실현손익 {실현손익:,.0f}원). 오늘은 매수 조건을 적지 않는다. "
          "갖고 있는 종목의 손절과 익절 조건은 계속 본다.")
    log.warning(안내)
    if not 오늘_닿음:
        send_message(안내)
    return True


# ───────────────────────── 조건 로그
def 조건_적기(code: str, 조건: str, 문구: str) -> bool:
    """조건에 닿은 것을 로그에 적는다. 같은 종목의 같은 조건은 하루 한 번만. 프로그램을 다시 켜도 기억한다."""
    오늘, 이름 = date.today().isoformat(), f"{code} {조건}"
    try:
        기록 = json.loads(조건_기록.read_text(encoding="utf-8"))
        적은것 = list(기록["적은것"]) if 기록["날짜"] == 오늘 else []
    except (OSError, ValueError, KeyError, TypeError):
        적은것 = []
    if 이름 in 적은것:
        return False
    log.info(f"[조건 닿음] {문구} 주문은 내지 않는다.")
    조건_기록.parent.mkdir(exist_ok=True)
    조건_기록.write_text(json.dumps({"날짜": 오늘, "적은것": 적은것 + [이름]}, ensure_ascii=False), encoding="utf-8")
    return True


def 매도조건_보기(row, pos: dict, 현재가: int):
    """갖고 있는 종목이 손절이나 익절 조건에 닿았는지 보고 로그에 적는다."""
    손절률, 목표수익률 = float(row["손절률"]), float(row["목표수익률"])
    if config.USE_SPLIT_EXIT:
        from exit_split import check_split_exit
        수량, 이유 = check_split_exit(pos, 현재가, 손절률)
        조건 = f"손절 -{손절률:g}%" if 이유 == "손절" else 이유
    else:
        수량, 이유 = pos["잔고수량"], exit_reason(현재가, pos["평균단가"], 목표수익률, 손절률)
        조건 = f"손절 -{손절률:g}%" if 이유 == "손절" else f"익절 +{목표수익률:g}%"
    if 이유:
        수익률 = 현재가 / pos["평균단가"] - 1
        조건_적기(row["종목코드"], 조건, f"{row['종목명']} 현재가 {현재가:,}원, {조건} 조건. "
                                  f"산 값 {pos['평균단가']:,.0f}원보다 {수익률:+.1%}, 계산 수량 {수량}주.")


def 매수조건_보기(row, line: float, 현재가: int):
    """매수 기준선에 닿은 종목을 로그에 적는다. 투입금액으로 몇 주인지도 계산한다."""
    투입 = float(row["투입금액"])
    if config.MAX_PER_STOCK_PCT:
        투입 = min(투입, config.SEED * config.MAX_PER_STOCK_PCT / 100)
    조건_적기(row["종목코드"], f"매수 {기준_이름(row)}", f"{row['종목명']} 현재가 {현재가:,}원, 매수 기준선 {line:,.0f}원"
                                              f"({기준_이름(row)}). 계산 수량 {int(투입 // 현재가)}주.")


# ───────────────────────── 전략 루프
def run_strategy(토큰=None, rows=None, 전략명="눌림", 매수허용=lambda: True):
    """
    장이 열려 있는 동안 관심종목을 돌며 매수·매도 조건에 닿았는지 본다. 주문은 내지 않고 로그만 남긴다.
    rows: 이 전략이 맡을 종목만 고를 때 (예: 엔벨롭 전략은 매수기준이 '엔벨롭 하단'인 종목만)
    """
    if not running.잠그기():                             # main.py에서 불렀으면 이미 잠겨 있어 그대로 지나간다
        log.error(f"[{전략명}] 조건 지켜보기가 이미 켜져 있다. 새로 시작하지 않는다.")
        return
    get_token()                                          # 토큰 확인 (저장된 토큰 재사용)
    wl = load_watchlist()
    if rows is not None:
        wl = wl[rows(wl)]
    if wl.empty:
        from disclaimer import 빈_관심종목
        log.warning(f"[{전략명}] {빈_관심종목}")
        return
    lines = prepare_lines(wl)
    알린_빈칸 = []
    log.info(f"[{전략명}] 시작 — 종목 {len(wl)}개, 기준선 {len(lines)}개 준비. {엔진안내}")

    while now_hm() < config.MARKET_CLOSE:
        h = get_holdings()
        if h is None:                                    # 잔고 응답이 비면 이번 바퀴는 건너뛴다
            time.sleep(5)
            continue
        보유 = {x["종목코드"]: x for x in h["보유종목"]}
        if config.USE_SPLIT_EXIT:
            from exit_split import 판_종목_지우기
            판_종목_지우기(보유)

        매수멈춤 = 손실한도_닿음(h["실현손익"], 전략명)       # 닿으면 매수 조건만 멈춘다

        wl = load_watchlist()                            # 대시보드에서 바꾼 내용도 반영
        if rows is not None:
            wl = wl[rows(wl)]
        안내 = 빈칸_안내(wl)
        for 줄 in 안내:                                   # 같은 안내를 바퀴마다 되풀이하지 않는다
            if 줄 not in 알린_빈칸:
                log.warning(f"[{전략명}] {줄}")
        알린_빈칸 = 안내
        lines = prepare_lines(wl, lines)
        시세받음 = False
        for _, row in wl.iterrows():
            code = row["종목코드"]
            if 빈칸(row):
                continue
            q = get_quote(code)
            if not q or not q["현재가"]:
                continue
            if not 시세받음:
                log.info(f"시세 수신 {code} 현재가 {q['현재가']:,}")  # 운영 카드: 마지막 시세 시각
                시세받음 = True

            # ── 매도 조건: 증권사 잔고에 있는 종목만 본다
            if code in 보유:
                if row["매도상태"] != "매도" and 보유[code]["평균단가"] > 0:
                    매도조건_보기(row, 보유[code], q["현재가"])

            # ── 매수 조건
            elif not 매수멈춤 and row["매수상태"] == "대기" and not (config.MAX_HOLDINGS and len(보유) >= config.MAX_HOLDINGS):
                line = lines.get(code, (None, None))[1]
                if should_buy(q["현재가"], line) and 매수허용():
                    매수조건_보기(row, line, q["현재가"])
            time.sleep(1)                                 # 종목마다 1초 — 호출 한도 안배
        time.sleep(config.LOOP_SECONDS)
    log.info(f"[{전략명}] 종료")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_strategy()
