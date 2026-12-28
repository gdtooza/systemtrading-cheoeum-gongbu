"""
네트워크 없이 돌리는 계산 로직 점검 (증권사·야후에 접속하지 않는다).
실행: python tests/test_logic.py      (저장소 맨 위 폴더에서)
코드를 고친 뒤 이게 통과하면, 적어도 계산 규칙은 안 깨졌다는 뜻이다.
"""
import json
import shutil
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
for sub in ("trading", "ch05_python_basics", "ch07_strategies"):
    sys.path.insert(0, str(ROOT / sub))
# 설치 안 된 외부 라이브러리는 빈 모듈로 대신한다 (여기서는 계산만 본다)
for m in ("yfinance", "OpenDartReader", "FinanceDataReader"):
    sys.modules.setdefault(m, types.ModuleType(m))

ok = 0


def check(cond, msg):
    global ok
    assert cond, msg
    ok += 1


def ohlc(closes, lows=None, highs=None, opens=None):
    idx = pd.bdate_range("2024-01-01", periods=len(closes))
    c = np.array(closes, float)
    return pd.DataFrame({"Open": opens if opens is not None else c, "High": highs if highs is not None else c * 1.01,
                         "Low": lows if lows is not None else c * 0.99, "Close": c, "Volume": 1000}, index=idx)


# ── Ch5 백테스트: 신호 다음 날 시가 매수, 그날 종가 매도
import backtest_ma5 as bt
closes = [100, 100, 100, 100, 100, 99, 98, 103, 104, 102]
opens = [100, 100, 100, 100, 100, 99, 98, 101, 105, 103]
df = ohlc(closes, opens=np.array(opens, float))
t = bt.run_backtest(df)
check(len(t) == 1 and t.iloc[0]["매수가"] == 105 and t.iloc[0]["매도가"] == 104, f"백테스트 진입/청산 {t}")
s = bt.summarize(t)
check(s["매매수"] == 1 and s["승률(%)"] == 0.0, "요약")
t2 = bt.run_backtest(df, bt.FEE, bt.TAX)
check(t2.iloc[0]["수익률(%)"] < t.iloc[0]["수익률(%)"], "비용 반영하면 수익률이 낮아져야 한다")

# ── Ch5 trade_log 분석
import analyze_trade_log as atl
tl = pd.DataFrame({"매수조건": ["7일선", "7일선", "15일선"], "수익률": [5.0, -3.0, 4.0]})
st = atl.전략별_통계(tl).set_index("전략")
check(abs(st.loc["7일선", "기대값(%)"] - 1.0) < 1e-9, "기대값 = 0.5*5 + 0.5*(-3) = 1")

# ── LS 공통
import ls_api
check(ls_api.plain_code("A005930") == "005930", "종목코드 정리")

# ── 조회 TR만 보낸다 — 목록에 없는 TR(국내·해외 주문, 정정, 취소)은 요청 없이 거절한다 (가짜 응답)
import os
import tempfile
import time
import get_token as gt


class 가짜응답:
    def __init__(self, 내용, 코드=200):
        self.status_code, self.내용, self.headers, self.text = 코드, 내용, {}, str(내용)

    def json(self):
        return self.내용


보낸TR = []
원래_post, 원래_토큰, 원래_알림, 원래_키 = ls_api.requests.post, ls_api.get_token, ls_api._notify, os.environ.get("LS_APP_KEY")
ls_api.requests.post = lambda url, headers=None, **k: 보낸TR.append(headers["tr_cd"]) or 가짜응답({"rsp_cd": "00000"})
ls_api.get_token, ls_api._notify = (lambda: "가짜토큰"), (lambda m: None)
try:
    for tr in ("CSPAT00601", "CSPAT00701", "CSPAT00801", "COSAT00301", "COSAT00311", "t0425", "", "cspat00601"):
        check(ls_api.call("/stock/order", tr, {}) is None, f"{tr} 거절")
        check(ls_api.call("/stock/order", tr, {}, return_headers=True) == (None, {}), f"{tr} 거절 (연속조회 형식)")
    check(not 보낸TR, f"거절한 요청은 증권사로 나가지 않는다 {보낸TR}")
    for tr in ls_api.조회TR:
        check(ls_api.call("/조회", tr, {}) == {"rsp_cd": "00000"}, f"{tr} 조회는 보낸다")
    check(보낸TR == list(ls_api.조회TR), "조회 TR만 나갔다")

    # 앱키를 바꾸면 저장된 토큰을 다시 쓰지 않는다
    with tempfile.TemporaryDirectory() as d:
        원래_파일, gt.TOKEN_FILE = gt.TOKEN_FILE, Path(d) / "token.json"
        try:
            os.environ["LS_APP_KEY"] = "키A"
            저장 = {"access_token": "토큰A", "expires_at": time.time() + 9999, "key": gt.앱키_지문()}
            gt.TOKEN_FILE.write_text(json.dumps(저장), encoding="utf-8")
            check(gt._저장된_토큰() == "토큰A", "같은 키면 저장된 토큰을 쓴다")
            os.environ["LS_APP_KEY"] = "키B"
            check(gt._저장된_토큰() is None, "키를 바꾸면 새로 받는다")
            os.environ["LS_APP_KEY"] = ""
            저장.pop("key")
            gt.TOKEN_FILE.write_text(json.dumps(저장), encoding="utf-8")
            check(gt._저장된_토큰() is None, "어느 키로 받았는지 모르는 옛 토큰은 쓰지 않는다")
        finally:
            gt.TOKEN_FILE = 원래_파일
finally:
    ls_api.requests.post, ls_api.get_token, ls_api._notify = 원래_post, 원래_토큰, 원래_알림
    os.environ.pop("LS_APP_KEY", None)
    if 원래_키 is not None:
        os.environ["LS_APP_KEY"] = 원래_키

# ── 종목명: LS증권이 20바이트에서 잘라 깨진 끝 글자를 뗀다
for 받은, 답 in (("KODEX CD금리액티브(\ufffd", "KODEX CD금리액티브"), ("KODEX CD금리액티브(", "KODEX CD금리액티브"),
               ("KODEX 골드선물(H)", "KODEX 골드선물(H)"), (" 삼성전자 ", "삼성전자"), (None, "")):
    check(ls_api.이름_정리(받은) == 답, f"종목명 정리 {받은!r}")

# ── 잔고 조회: 연속조회까지 합치는지 (가짜 응답)
import get_holdings as gh
pages = [({"t0424OutBlock": {"sunamt": "1000", "tappamt": "800", "tdtsunik": "50", "dtsunik": "-20", "sunamt1": "200", "cts_expcode": "000660"},
           "t0424OutBlock1": [{"expcode": "005930", "hname": "삼성전자", "janqty": "10", "mdposqt": "10", "pamt": "70000", "price": "72000",
                               "appamt": "720000", "dtsunik": "20000", "sunikrt": "2.86"}]}, {"tr_cont": "Y"}),
         ({"t0424OutBlock": {"cts_expcode": ""},
           "t0424OutBlock1": [{"expcode": "000660", "hname": "SK하이닉스", "janqty": "2", "mdposqt": "2", "pamt": "180000", "price": "170000",
                               "appamt": "340000", "dtsunik": "-20000", "sunikrt": "-5.5"},
                              {"expcode": "035420", "hname": "NAVER", "janqty": "0"}]}, {"tr_cont": "N"})]
첫쪽, 둘째쪽 = pages


def 잔고답(*답들):
    답 = iter(답들)
    gh.call = lambda *a, **k: next(답)
    return gh.get_holdings(), next(답, "다 씀")


h, _ = 잔고답(첫쪽, 둘째쪽)
check(len(h["보유종목"]) == 2 and h["추정순자산"] == 1000 and h["실현손익"] == -20, f"잔고 연속조회 {h}")
check(잔고답((None, {}))[0] is None, "첫 조회 실패는 None")
check(잔고답(첫쪽, (None, {}))[0] is None, "연속조회 중간에 실패하면 일부만 돌려주지 않고 None")
check(잔고답(첫쪽, ({"rsp_cd": "IGW00121", "rsp_msg": "에러"}, {}))[0] is None, "에러 응답도 실패로 본다")
빈답 = ({"rsp_cd": "00000", "rsp_msg": "조회가 완료되었습니다."}, {})
check(잔고답(빈답)[0]["보유종목"] == [], "빈 잔고는 실패가 아니다")
gh.call = lambda *a, **k: 빈답
check(gh.holding_map() == {}, "holding_map: 빈 잔고는 {}")
gh.call = lambda *a, **k: (None, {})
check(gh.holding_map() is None, "holding_map: 실패는 None")

# ── Ch6 전략 판단
import strategy_pullback as sp
closes = pd.Series([100.0] * 10 + [110.0] * 7)
def 기준(이름, 기간, 폭=None):
    return {"매수기준": 이름, "기간": 기간, "엔벨롭폭": 폭}


check(abs(sp.buy_line(기준("이평선", 7), closes) - 110) < 1e-9, "7일선 기준선")
계단 = pd.Series(range(1, 101), dtype=float)                 # 1, 2, … 100
for n in (5, 7, 10, 15, 20, 60):
    check(abs(sp.buy_line(기준("이평선", n), 계단) - (100 - (n - 1) / 2)) < 1e-9, f"{n}일선도 계산한다")
check(sp.buy_line(기준("이평선", 60), 계단.head(59)) is None, "종가가 모자라면 계산하지 않는다")
check(sp.buy_line(기준("엔벨롭 하단", 20), 계단) is None and sp.buy_line(기준(None, 20), 계단) is None
      and sp.buy_line(기준("이평선", float("nan")), 계단) is None, "칸이 비면 계산하지 않는다")
check(sp.필요한_일수(기준("이평선", 60)) > 61 and sp.필요한_일수(기준("이평선", 5)) == 60, "기간에 맞춰 일봉을 받는다")
check([sp.기준_이름(기준("이평선", 20.0)), sp.기준_이름(기준("엔벨롭 하단", 20, 20)), sp.기준_이름(기준(None, 20))]
      == ["20일선", "엔벨롭 하단 (20일선 -20%)", "매수기준 없음"], "읽기 쉬운 이름")
# 장이 끝나기 전에는 오늘 봉을 빼고, 끝난 뒤에는 넣는다
from datetime import datetime
일봉 = pd.DataFrame({"date": pd.to_datetime(["2026-12-21", "2026-12-22"]), "close": [100, 200]})
check(sp.매수_기준선(기준("이평선", 1), 일봉, datetime(2026, 12, 22, 10, 0)) == 100, "장중에는 전날까지")
check(sp.매수_기준선(기준("이평선", 1), 일봉, datetime(2026, 12, 22, 18, 0)) == 200, "저녁에는 오늘까지(내일의 기준선)")
check(sp.매수_기준선(기준("이평선", 1), 일봉, datetime(2026, 12, 23, 9, 0)) == 200, "저녁에 본 값과 다음 날 아침 엔진 값이 같다")
check(sp.should_buy(110.9, 110, 0.01) and not sp.should_buy(111.2, 110, 0.01), "부근(델타 1%)")
env = sp.buy_line(기준("엔벨롭 하단", 20, 20), pd.Series([100.0] * 20))
check(abs(env - 80) < 1e-9, "엔벨롭 하단 = 20일선 × 0.8")
check(sp.exit_reason(104, 100, 4, 5) == "익절" and sp.exit_reason(95, 100, 4, 5) == "손절" and sp.exit_reason(101, 100, 4, 5) is None, "익절/손절")

# ── 옛 칸(매수조건·단기이평·장기이평)으로 된 관심종목도 읽는다
옛칸 = "종목코드,종목명,매수조건,단기이평,장기이평,목표수익률,손절률,투입금액,매수상태,매도상태"
with tempfile.TemporaryDirectory() as d:
    원래_WL, sp.WATCHLIST = sp.WATCHLIST, Path(d) / "watchlist.csv"
    try:
        sp.WATCHLIST.write_text("\n".join([옛칸, "000001,가,7일선,7,15,4,5,1000000,대기,대기", "000002,나,15일선,,,4.5,5,1000000,대기,대기",
                                           "000003,다,7일선,20,30,8,3,1000000,보유,대기", "000004,라,엔벨롭하단,20,20,4,5,500000,대기,매도"]),
                                encoding="utf-8-sig")
        wl = sp.load_watchlist()
        check([sp.기준_이름(r) for _, r in wl.iterrows()] == ["7일선", "15일선", "20일선", "엔벨롭 하단 (20일선 -20%)"],
              "옛 엔진이 실제로 쓰던 기간으로 바꿔 읽는다")
        check(list(wl.columns) == sp.관심종목_칸 and wl["종목코드"][0] == "000001" and wl["매수상태"][2] == "보유", "칸 순서와 나머지 값은 그대로")
        sp.save_watchlist(wl)
        글 = sp.WATCHLIST.read_text(encoding="utf-8-sig").splitlines()
        check(글[1:3] == ["000001,가,이평선,7,,4,5,1000000,대기,대기", "000002,나,이평선,15,,4.5,5,1000000,대기,대기"], f"새 칸으로 저장 {글}")
        check(sp.load_watchlist().equals(wl), "저장했다 다시 읽어도 같다")
        sp.WATCHLIST.write_text(옛칸 + "\n", encoding="utf-8-sig")
        check(sp.load_watchlist().empty and list(sp.load_watchlist().columns) == sp.관심종목_칸, "제목 줄만 있는 옛 파일")
    finally:
        sp.WATCHLIST = 원래_WL
예시 = sp.새칸으로(pd.read_csv(ROOT / "trading" / "watchlist_example.csv", dtype={"종목코드": str}))
check([sp.기준_이름(r) for _, r in 예시.iterrows()] == ["20일선", "10일선", "엔벨롭 하단 (20일선 -20%)"], "예시 파일")

# ── 관심종목 저장 전 검사
import webutil
좋은것, 문제 = webutil.watchlist_검사(예시.assign(종목코드=["5930", "000660", "035420"], 엔벨롭폭=[9, None, 20]))
check(not 문제 and 좋은것["종목코드"][0] == "005930" and pd.isna(좋은것["엔벨롭폭"][0]), "앞의 0을 채우고, 이평선이면 폭을 비운다")
for 바꿈, 말 in (({"매수기준": None}, "매수기준"), ({"기간": 0}, "기간"), ({"손절률": 0}, "손절률"), ({"엔벨롭폭": 0}, "엔벨롭 폭"),
               ({"기간": 7.5}, "정수"), ({"종목코드": "005930"}, "두 번")):
    _, 문제 = webutil.watchlist_검사(예시.assign(**바꿈))
    check(any(말 in m for m in 문제), f"막아야 한다: {바꿈} {문제}")
오장 = sp.새칸으로(pd.read_csv(ROOT / "ch05_python_basics" / "watchlist.csv", dtype={"종목코드": str}))
check(list(오장.columns) == sp.관심종목_칸 and 오장["투입금액"].isna().all(), "5장 파일을 넣어도 없는 칸은 빈칸으로 생긴다")
check(not webutil.watchlist_검사(오장)[1] and sp.빈칸(오장.iloc[0]) == ["투입금액(원)"], "5장 파일도 저장되고, 투입금액을 넣으라고 안내한다")
엔진뒤 = pd.concat([예시.assign(매수상태=["보유", "대기", "대기"]), 예시.head(1).assign(종목코드="111111")], ignore_index=True)
편집뒤 = 예시.assign(손절률=[3, 5, 5], 매수상태=["대기", "보유", "대기"]).drop(index=2)
합 = webutil.그사이_바뀐_것_지키기(예시, 편집뒤, 엔진뒤).set_index("종목코드")
check(list(합.index) == ["005930", "000660", "111111"], "지운 종목은 지우고, 다른 화면에서 넣은 종목은 남긴다")
check(합.loc["005930", "매수상태"] == "보유" and 합.loc["005930", "손절률"] == 3 and 합.loc["000660", "매수상태"] == "보유",
      "그사이 바뀐 상태는 지키고, 사람이 고친 값은 넣는다")

# ── 빈칸: 숫자를 비워 두고 저장할 수 있고, 비어 있으면 무엇을 넣어야 하는지 알린다
빈종목 = pd.DataFrame([{"종목코드": "000005", "종목명": "빈칸이", **sp.새종목}])
check(all(sp.새종목[칸] is None for 칸 in sp.숫자칸_이름), "새 종목의 숫자 칸은 모두 비어 있다")
check(not webutil.watchlist_검사(빈종목)[1], "빈칸인 채로 저장할 수 있다")
check(sp.빈칸(빈종목.iloc[0]) == ["기간(일)", "목표수익률(%)", "손절률(%)", "투입금액(원)"], "이평선이면 엔벨롭 폭은 묻지 않는다")
check("엔벨롭 폭(%)" in sp.빈칸(빈종목.assign(매수기준="엔벨롭 하단").iloc[0]), "엔벨롭 하단이면 폭도 넣어야 한다")
check(sp.빈칸_안내(예시) == [] and sp.빈칸_안내(빈종목) == ["빈칸이: 기간(일), 목표수익률(%), 손절률(%), 투입금액(원)을(를) 넣어야 계산한다."], "안내 문구")
check(sp.기준_이름(빈종목.iloc[0]) == "이평선 (빈칸 있음)", "빈칸이 있는 종목의 이름")

# ── Ch6 엔진 — 조건에 닿으면 로그만 남긴다. 증권사로는 조회만 나가고, 관심종목과 매매 기록은 그대로다 (가짜 증권사 응답)
import logging
import subprocess
import exit_split as es
import get_price
import running


class 로그모으기(logging.Handler):
    def __init__(self):
        super().__init__()
        self.줄들 = []

    def emit(self, record):
        self.줄들.append(record.getMessage())


모음, 엔진로그 = 로그모으기(), logging.getLogger("trading")
시세 = {"000001": 100, "000002": 105, "000003": 94, "000004": 150, "000005": 100}   # 기준선 100 부근 / +5% / −6% / 기준선 위 / 빈칸
잔고 = {"000002": 10, "000003": 10}
손익 = {"값": 0}
요청 = []


def 가짜_증권사(url, headers=None, json=None, timeout=None):
    """실제 요청이 나가는 자리에서 받아, 어떤 TR이 나갔는지 적고 가짜 답을 준다."""
    tr = headers["tr_cd"]
    요청.append(tr)
    if tr == "t0424":
        return 가짜응답({"rsp_cd": "00000", "t0424OutBlock": {"dtsunik": 손익["값"], "cts_expcode": ""}, "t0424OutBlock1": [
            {"expcode": c, "hname": c, "janqty": n, "mdposqt": n, "pamt": 100} for c, n in 잔고.items()]})
    if tr == "t1101":
        c = json["t1101InBlock"]["shcode"]
        return 가짜응답({"rsp_cd": "00000", "t1101OutBlock": {"hname": c, "price": 시세[c], "offerho1": 시세[c], "bidho1": 시세[c]}})
    if tr == "t8451":
        날들 = pd.bdate_range(end=pd.Timestamp.today().normalize() - pd.Timedelta(days=1), periods=20)
        return 가짜응답({"rsp_cd": "00000", "t8451OutBlock1": [
            {"date": f"{x:%Y%m%d}", "open": 100, "high": 100, "low": 100, "close": 100, "jdiff_vol": 1} for x in 날들]})
    raise AssertionError(f"조회가 아닌 요청이 나갔다: {tr}")


원래_파일로그, logging.FileHandler = logging.FileHandler, lambda *a, **k: logging.NullHandler()
import main as 메인
logging.FileHandler = 원래_파일로그
원래_엔진 = (sp.WATCHLIST, sp.조건_기록, sp.손실한도_기록, es.STATE, running.잠금파일, sp.get_token, sp.send_message, sp.now_hm,
         time.sleep, gh.call, ls_api.requests.post, ls_api.get_token, ls_api._notify)
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    sp.WATCHLIST, sp.조건_기록, sp.손실한도_기록 = d / "watchlist.csv", d / "state" / "conditions.json", d / "state" / "daily_loss.json"
    es.STATE, running.잠금파일 = d / "state" / "split_state.json", d / "state" / "engine.lock"
    기록파일 = d / "trade_log.csv"
    기록파일.write_text("날짜,종목명\n", encoding="utf-8")
    처음_관심 = ("\ufeff" + ",".join(sp.관심종목_칸) + "\r\n"
             "000001,매수후보,이평선,7,,4,5,1050,대기,대기\r\n000002,익절후보,이평선,7,,4,5,1000000,보유,대기\r\n"
             "000003,손절후보,이평선,7,,4,5,1000000,보유,대기\r\n000004,비싼것,이평선,7,,4,5,1000000,대기,대기\r\n"
             "000005,빈칸이,이평선,,,,,,대기,대기\r\n").encode()
    알림 = []
    sp.get_token = lambda: None
    sp.send_message = lambda m: 알림.append(m) or False          # 텔레그램을 설정하지 않아도(False) 되풀이하지 않는다
    gh.call = ls_api.call
    ls_api.requests.post, ls_api.get_token, ls_api._notify = 가짜_증권사, (lambda: "가짜토큰"), (lambda m: None)
    time.sleep = lambda s: None
    엔진로그.addHandler(모음)
    원래_레벨 = 엔진로그.level
    엔진로그.setLevel(logging.INFO)
    닿음 = lambda: [m for m in 모음.줄들 if "[조건 닿음]" in m]

    def 돌리기(새날=True, 관심=처음_관심):
        """같은 시세로 네 바퀴 돌리고 '[조건 닿음]' 줄을 돌려준다."""
        if 새날:
            sp.조건_기록.unlink(missing_ok=True)
        sp.WATCHLIST.write_bytes(관심)
        모음.줄들.clear()
        요청.clear()
        바퀴 = iter(["09:00"] * 4 + ["15:30"])
        sp.now_hm = lambda: next(바퀴)
        sp.run_strategy()
        check(set(요청) == {"t0424", "t1101", "t8451"}, f"증권사로는 조회만 나간다 {set(요청)}")
        check(sp.WATCHLIST.read_bytes() == 관심 and 기록파일.read_text(encoding="utf-8") == "날짜,종목명\n"
              and not list(d.glob("trade_log*"))[1:], "관심종목과 매매 기록은 바뀌지 않는다")
        return 닿음()
    try:
        줄들 = 돌리기()
        check(줄들 == ["[조건 닿음] 매수후보 현재가 100원, 매수 기준선 100원(7일선). 계산 수량 10주. 주문은 내지 않는다.",
                     "[조건 닿음] 익절후보 현재가 105원, 익절 +4% 조건. 산 값 100원보다 +5.0%, 계산 수량 10주. 주문은 내지 않는다.",
                     "[조건 닿음] 손절후보 현재가 94원, 손절 -5% 조건. 산 값 100원보다 -6.0%, 계산 수량 10주. 주문은 내지 않는다."],
              f"네 바퀴를 돌아도 조건마다 한 줄 {줄들}")
        check(sum("빈칸이: 기간(일)" in m for m in 모음.줄들) == 1, "빈칸이 있는 종목은 건너뛰고 무엇을 넣을지 한 번 알린다")
        check(not 알림, "조건에 닿아도 텔레그램은 보내지 않는다")
        check(돌리기(새날=False) == [], "프로그램을 다시 켜도 같은 조건은 하루 한 번")
        check(len(돌리기(False, 처음_관심.replace("매수후보,이평선,7".encode(), "매수후보,이평선,5".encode()))) == 1, "기준을 바꾸면 다른 조건으로 본다")
        sp.조건_기록.write_text(json.dumps({"날짜": "2020-01-01", "적은것": ["000001 매수 7일선"]}), encoding="utf-8")
        check(len(돌리기(새날=False)) == 3, "다음 날에는 다시 적는다")
        sp.조건_기록.write_text("깨진 파일", encoding="utf-8")
        check(len(돌리기(새날=False)) == 3, "기록 파일이 깨져도 멈추지 않는다")
        check(len(돌리기(관심=처음_관심.replace("1050,대기".encode(), "1050,보유".encode()))) == 2, "매수상태가 '보유'면 매수 조건을 적지 않는다")

        # 분할 매도(4%에 70%, 9%에 나머지, 3일 정리): 수량만 계산한다
        sp.config.USE_SPLIT_EXIT = True
        줄들 = 돌리기()
        check("익절 4% 조건" in 줄들[1] and "계산 수량 7주" in 줄들[1] and "계산 수량 10주" in 줄들[2], f"분할 매도 수량 {줄들}")
        sp.config.USE_SPLIT_EXIT = False
        es.STATE.unlink()
        pos = {"종목코드": "000002", "평균단가": 100, "잔고수량": 10}
        check([es.check_split_exit(pos, 105, 5) for _ in range(2)] == [(7, "익절 4%")] * 2, "팔지 않았으면 단계가 넘어가지 않는다")
        남은 = pos | {"잔고수량": 3}
        check(es.check_split_exit(남은, 105, 5) == (0, None) and es.check_split_exit(남은, 110, 5) == (3, "익절 9%"), "직접 7주를 팔면 9%를 본다")
        check(es.check_split_exit(pos | {"잔고수량": 20}, 105, 5) == (14, "익절 4%"), "더 샀으면 처음 수량을 다시 센다")
        es.판_종목_지우기({})
        check(json.loads(es.STATE.read_text(encoding="utf-8")) == {}, "다 팔았으면 기록을 지운다")

        # 계좌 안전장치: 새 매수 조건만 멈추고 손절·익절 조건은 계속 본다. 손실 한도 알림은 하루 한 번
        sp.config.MAX_HOLDINGS = 2
        check(len(돌리기()) == 2, "동시 보유 수에 닿으면 매수 조건을 적지 않는다")
        sp.config.MAX_HOLDINGS, sp.config.MAX_PER_STOCK_PCT, 원래_시드 = None, 10, sp.config.SEED
        sp.config.SEED = 5000
        check("계산 수량 5주" in 돌리기()[0], "한 종목 최대 비중까지만 계산한다")
        sp.config.MAX_PER_STOCK_PCT, sp.config.SEED = None, 원래_시드

        def 한도로_돌리기(값, 한도=-2):
            sp.config.DAILY_LOSS_LIMIT_PCT, 손익["값"] = 한도, 값
            return len(돌리기())
        한도알림 = lambda: sum("손실 한도" in m for m in 알림)
        시드, 모두, 매도만 = sp.config.SEED, 3, 2
        check(한도로_돌리기(-시드, 한도=None) == 모두 and 한도알림() == 0, "한도를 비우면 꺼져 있다")
        check(한도로_돌리기(-시드 * 0.02 + 1) == 모두 and 한도알림() == 0, "한도에 닿기 전")
        check(한도로_돌리기(-시드 * 0.02) == 매도만 and 한도알림() == 1, "한도에 닿으면 매수 조건만 멈춘다. 네 바퀴를 돌아도 알림은 한 번")
        check(한도로_돌리기(-시드 * 0.03) == 매도만 and 한도알림() == 1, "다시 켜도 알림은 하루 한 번")
        check(한도로_돌리기(0) == 매도만, "손익이 나아져도 그날은 멈춘다")
        check(한도로_돌리기(-시드 * 0.03, 한도=-5) == 모두, "한도를 바꾸고 다시 켜면 새 한도로 본다")
        check(한도로_돌리기(-시드 * 0.06, 한도=-5) == 매도만 and 한도알림() == 1, "새 한도에 닿아도 알림은 하루 한 번")
        sp.손실한도_기록.write_text(json.dumps({"날짜": "2020-01-01", "한도": -2}), encoding="utf-8")
        check(한도로_돌리기(0) == 모두, "다음 날에는 다시 본다")
        check(한도로_돌리기(-시드 * 0.02) == 매도만 and 한도알림() == 2, "다음 날 다시 닿으면 다시 알린다")
        sp.손실한도_기록.write_text("깨진 파일", encoding="utf-8")
        check(한도로_돌리기(-시드 * 0.02) == 매도만, "손실 기록 파일이 깨져도 멈추지 않는다")
        sp.config.DAILY_LOSS_LIMIT_PCT, 손익["값"] = None, 0

        # 잔고를 못 받으면 그 바퀴는 아무 조건도 보지 않는다
        원래_잔고, sp.get_holdings = sp.get_holdings, lambda: None
        모음.줄들.clear()
        sp.조건_기록.unlink(missing_ok=True)
        바퀴 = iter(["09:00"] * 3 + ["15:30"])
        sp.now_hm = lambda: next(바퀴)
        sp.run_strategy()
        check(닿음() == [], "잔고 조회 실패")
        sp.get_holdings = 원래_잔고

        # 장중에 기간을 바꾸거나 종목을 넣으면 다음 바퀴에 기준선을 다시 구한다
        wl = sp.load_watchlist().head(1)
        lines = sp.prepare_lines(wl)
        요청.clear()
        check(sp.prepare_lines(wl, lines) == lines and not 요청, "바뀐 것이 없으면 다시 받지 않는다")
        새 = pd.concat([wl.assign(기간=5.0), wl.assign(종목코드="000004")], ignore_index=True)
        lines = sp.prepare_lines(새, lines)
        check(요청 == ["t8451"] * 2 and lines["000001"][0] == "5일선", "바뀐 종목과 새 종목만 다시 받는다")
        running.풀기()

        # main.py: 두 개를 켜지 않는다. 프로그램이 갑자기 꺼져도 잠금은 풀린다
        켠것, 보낸글 = [], []
        메인.get_token, 메인.장_시작_대기 = (lambda: "토큰"), (lambda: None)
        메인.run_strategy = lambda *a, **k: 켠것.append(1)
        메인.send_message = lambda m: 보낸글.append(m) or True
        메인.datetime = types.SimpleNamespace(now=lambda: pd.Timestamp("2026-12-23 09:00"))
        잠금코드 = ("import sys, pathlib; sys.path.insert(0, sys.argv[1]); import running; "
                 "running.잠금파일 = pathlib.Path(sys.argv[2]); print(running.잠그기(), flush=True); input()")
        다른것 = subprocess.Popen([sys.executable, "-c", 잠금코드, str(ROOT / "trading"), str(running.잠금파일)],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        try:
            check(다른것.stdout.readline().strip() == "True" and not running.잠그기(), "다른 프로그램이 돌고 있으면 잠그지 못한다")
            메인.main()
            check(not 켠것 and "이미 켜져" in 보낸글[0], "두 개를 켜지 않는다")
        finally:
            다른것.kill()
            다른것.communicate()
        메인.main()
        check(len(켠것) == 1 and "주문은 내지 않는다" in 보낸글[1], "그 프로그램이 꺼지면 켤 수 있다. 시작 알림에 주문하지 않는다고 적는다")
    finally:
        running.풀기()
        엔진로그.removeHandler(모음)
        엔진로그.setLevel(원래_레벨)
        sp.config.USE_SPLIT_EXIT = False
        (sp.WATCHLIST, sp.조건_기록, sp.손실한도_기록, es.STATE, running.잠금파일, sp.get_token, sp.send_message, sp.now_hm,
         time.sleep, gh.call, ls_api.requests.post, ls_api.get_token, ls_api._notify) = 원래_엔진

# ── Ch7 단기매매 분할 매도 70·30 (4% · 9%)
q, s1, r = es.decide(0, 0.041, 0, 100, 100, 0.05); check((q, s1) == (70, 1), "4% → 70%")
q, s2, r = es.decide(1, 0.061, 1, 30, 100, 0.05); check((q, s2) == (0, 1), "6%에서는 아직 안 판다")
q, s3, r = es.decide(1, 0.091, 2, 30, 100, 0.05); check((q, s3) == (30, 2), "9% → 남은 전부")
q, _, r = es.decide(0, 0.01, 3, 100, 100, 0.05); check(q == 100 and "정리" in r, "3일 지나도 4% 미달 → 전량 정리")
q, _, r = es.decide(0, 0.01, 2, 100, 100, 0.05); check(q == 0, "2일째에는 아직 정리하지 않는다")
q, _, r = es.decide(1, 0.02, 2, 30, 100, 0.05); check(q == 0, "70%를 판 뒤 2일째에는 남은 30%를 들고 있다")
q, _, r = es.decide(1, 0.02, 3, 30, 100, 0.05); check(q == 30 and r == "보유 3일 정리", "70%를 판 뒤에도 3일이 지나면 남은 30%를 정리한다")
q, _, r = es.decide(0, 0.05, 3, 100, 100, 0.05); check(q == 100 and r == "보유 3일 정리", "3일째에 4%를 넘어도 70%가 아니라 전부 정리한다")
q, _, r = es.decide(1, 0.091, 3, 30, 100, 0.05); check(q == 30 and r == "익절 9%", "3일째에 9%면 이유는 익절")
q, _, r = es.decide(1, -0.051, 1, 30, 100, 0.05); check(q == 30 and r == "손절", "70%를 판 뒤에도 손절은 3일 전에 본다")
q, _, r = es.decide(0, -0.051, 0, 100, 100, 0.05); check(q == 100 and r == "손절", "손절은 보유일과 무관")

# 3일 세기: 산 날, 주말, 휴장일은 빼고 센다. 2026-12-23(수)에 사면 25일(성탄절)과 주말을 건너 24일, 28일, 29일이 1~3일째
장연날 = pd.DataFrame({"date": pd.to_datetime(["2026-12-22", "2026-12-23", "2026-12-24", "2026-12-28", "2026-12-29"])})
for 오늘, 답 in (("2026-12-23", 0), ("2026-12-24", 1), ("2026-12-25", 1), ("2026-12-27", 1), ("2026-12-28", 2), ("2026-12-29", 3)):
    check(es.거래일_세기("2026-12-23", 오늘, 장연날) == 답, f"거래일 세기 {오늘}")
check(es.거래일_세기("2026-12-23", "2026-12-29", pd.DataFrame()) == 0, "일봉을 못 받으면 세지 않는다")

원래_es = es.STATE, es.get_daily, es.date
받은횟수 = []
try:
    with tempfile.TemporaryDirectory() as d:
        es.STATE = Path(d) / "split_state.json"
        나머지 = {"종목코드": "000009", "평균단가": 100, "잔고수량": 3}
        def 그날(날짜, 가격=102, 일봉=장연날):
            es.date = types.SimpleNamespace(today=lambda: pd.Timestamp(날짜).date())
            es.get_daily = lambda c, n: 받은횟수.append(c) or (일봉 if 일봉.empty else 일봉[일봉["date"] <= 날짜])
            es.STATE.write_text(json.dumps({"000009": {"buy_date": "2026-12-23", "init_qty": 10}}), encoding="utf-8")
            return es.check_split_exit(나머지, 가격, 5)
        check(그날("2026-12-24") == (0, None) and not 받은횟수, "평일로도 3일이 안 됐으면 일봉을 받지 않는다")
        check(그날("2026-12-28") == (0, None) and len(받은횟수) == 1, "평일로는 3일이지만 휴장일을 빼면 2일이라 정리하지 않는다")
        check(그날("2026-12-29", 일봉=pd.DataFrame()) == (0, None), "일봉을 못 받으면 정리하지 않는다")
        받은횟수.clear()
        check([그날("2026-12-29") for _ in range(3)] == [(3, "보유 3일 정리")] * 3 and len(받은횟수) == 1, "3일째에 남은 30%를 정리한다. 일봉은 한 번만 받는다")
        check(그날("2026-12-24", 110) == (3, "익절 9%") and 그날("2026-12-24", 94) == (3, "손절"), "9%와 손절은 3일 전에도 본다")
finally:
    es.STATE, es.get_daily, es.date = 원래_es

# ── Ch7 마법공식 리밸런싱 계획
import magic_rebalance as mr
p = mr.plan(["A", "B", "C"], {"A": 10, "X": 5}, 1000.0, {"A": 100, "B": 50, "C": 200, "X": 100})
d = {r.티커: (r.구분, r.수량) for r in p.itertuples()}
check(d["X"] == ("매도", 5) and d["A"][0] == "유지", "빠진 종목 매도, 남은 종목 유지")
check(d["B"] == ("매수", 15) and d["C"] == ("매수", 3), f"(판 돈 500 + 예수금 1000) ÷ 2 = 750씩 {d}")
p2 = mr.plan(["A", "B"], {"A": 10}, 1000.0, {"A": 100, "B": 50}, 전체균등=True)
d2 = {r.티커: (r.구분, r.수량) for r in p2.itertuples()}
check(d2["B"] == ("매수", 20) and d2["A"] == ("유지", 10), f"전체 균등: 총 2000 → 1000씩 {d2}")

# 해외 잔고: 조회 실패(None)와 빈 잔고를 구분하고, 실패를 '다 팔렸다'로 보지 않는다
import ls_overseas as lo
원래_lo = lo.call
try:
    lo.call = lambda *a, **k: None
    check(lo.get_us_balance() is None, "해외 잔고: 응답이 없으면 None")
    lo.call = lambda *a, **k: {"rsp_cd": "IGW40014", "rsp_msg": "에러"}
    check(lo.get_us_balance() is None, "해외 잔고: 에러 응답도 None")
    lo.call = lambda *a, **k: {"rsp_cd": "00136", "COSOQ00201OutBlock2": {}, "COSOQ00201OutBlock3": [{"CrcyCode": "USD", "FcurrOrdAbleAmt": "50"}]}
    check(lo.get_us_balance() == {"외화예수금": 0, "외화주문가능금액": 50, "보유종목": []}, "해외 잔고: 빈 잔고는 실패가 아니다")
finally:
    lo.call = 원래_lo

# 직접 실행: 조회에 성공하면 계획표까지만 보여 주고, 하나라도 못 받으면 계산하지 않고 멈춘다 (가짜 응답)
import contextlib
import io
import runpy


def 직접_실행(파일):
    """(화면에 나온 글, 멈춘 이유)"""
    글, 이유 = io.StringIO(), ""
    with contextlib.redirect_stdout(글):
        try:
            runpy.run_path(str(파일), run_name="__main__")
        except SystemExit as e:
            이유 = str(e)
    return 글.getvalue(), 이유


해외잔고 = lambda 돈, **k: {"외화예수금": 돈, "외화주문가능금액": 돈, "보유종목": [{"티커": t, "수량": n} for t, n in k.items()]}
원래들 = lo.get_us_balance, lo.get_us_price, time.sleep, os.getcwd(), sys.argv, gh.get_holdings, get_price.get_quote
CH07 = ROOT / "ch07_strategies"
try:
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "magic_ranking.csv").write_text("티커\nA\nB\n", encoding="utf-8")
        shutil.copy(CH07 / "schd_reinvest.py", d)
        shutil.copy(CH07 / "_path.py", d)
        os.chdir(d)
        time.sleep = lambda s: None
        lo.get_us_price, lo.get_us_balance = (lambda t: 10.0), (lambda: 해외잔고(100.0, X=5, A=1))
        for 파일, 인자, 말 in (("magic_buy.py", [], "10주"), ("magic_rebalance.py", [], "매도 1 / 매수 1 / 유지 1"),
                           ("magic_rebalance.py", ["--all-equal"], "매도 1")):
            sys.argv = [파일] + 인자
            글, 이유 = 직접_실행(CH07 / 파일)
            check(말 in 글 and "계산 예시다. 주문하지 않는다." in 글 and not 이유, f"{파일}: 계획표까지만 {글} {이유}")
        # 순위 파일이 길어도 상위 N종목만 명단으로 본다. 처음 살 때(magic_buy)와 같은 수다
        (Path(d) / "magic_ranking.csv").write_text("티커\n" + "\n".join(f"T{i}" for i in range(1, 201)), encoding="utf-8")
        lo.get_us_balance = lambda: 해외잔고(3000.0, T1=1, T31=5)
        sys.argv = ["magic_rebalance.py"]
        글, 이유 = 직접_실행(CH07 / "magic_rebalance.py")
        check(mr.상위N == 30 and "상위 30종목" in 글 and "매도 1 / 매수 29 / 유지 1" in 글 and not 이유, f"상위 30종목만 명단으로 {글} {이유}")
        글, 이유 = 직접_실행(CH07 / "magic_buy.py")
        check("29종목" in 글 and "T31 " not in 글 and not 이유, f"처음 살 때도 상위 30종목 {글} {이유}")
        (Path(d) / "magic_ranking.csv").write_text("티커\nA\nB\n", encoding="utf-8")
        lo.get_us_balance = lambda: 해외잔고(100.0, X=5, A=1)
        lo.get_us_price = lambda t: None if t == "X" else 10.0
        글, 이유 = 직접_실행(CH07 / "magic_rebalance.py")
        check("종목이 있다: X." in 이유 and not 글, "현재가를 하나라도 못 받으면 계획을 세우지 않는다")

        # SCHD: 배당이 들어왔으면 수량까지 계산하고 예수금을 저장한다. 가격을 모르면 저장하지 않아 다음에 다시 알아본다
        기록 = Path(d) / "prev_cash.json"
        for 가격, 오늘, 말, 저장 in ((25.0, 200.0, "SCHD 4주", 200.0), (None, 200.0, "", 100), (25.0, 110.0, "배당 입금 없음", 110.0)):
            기록.write_text('{"cash": 100}')
            lo.get_us_price, lo.get_us_balance = (lambda t: 가격), (lambda: 해외잔고(오늘))
            글, 이유 = 직접_실행(Path(d) / "schd_reinvest.py")
            check(말 in 글 and bool(이유) == (가격 is None) and json.loads(기록.read_text())["cash"] == 저장, f"SCHD {가격} {오늘}: {글} {이유}")
        lo.get_us_balance = lambda: None
        for 파일 in ("magic_buy.py", "magic_rebalance.py", "schd_reinvest.py"):
            check(lo.해외안내 in 직접_실행((Path(d) if "schd" in 파일 else CH07) / 파일)[1], f"{파일}: 해외주식 안내")

        # 영구포트폴리오: 계획표까지만
        (Path(d) / "target_weights.csv").write_text("종목코드,종목명,목표비중\n000001,가,50\n000002,나,50\n", encoding="utf-8")
        gh.get_holdings = lambda: {"추정D2예수금": 1000, "보유종목": [{"종목코드": "000001", "잔고수량": 10, "평균단가": 100}]}
        get_price.get_quote = lambda c: {"현재가": 50}
        글, 이유 = 직접_실행(CH07 / "permanent_rebalance.py")
        check("매수" in 글 and "계산 예시다. 주문하지 않는다." in 글 and not 이유, f"영구포트폴리오 {글} {이유}")
        get_price.get_quote = lambda c: None
        check("종목이 있다: 000001, 000002." in 직접_실행(CH07 / "permanent_rebalance.py")[1], "현재가가 없으면 계획을 세우지 않는다")
        os.chdir(원래들[3])
finally:
    os.chdir(원래들[3])
    lo.get_us_balance, lo.get_us_price, time.sleep = 원래들[:3]
    sys.argv, gh.get_holdings, get_price.get_quote = 원래들[4:]

# ── Ch7 영구포트폴리오
import permanent_rebalance as pr
목표 = pd.DataFrame({"종목코드": ["1", "2", "3", "4"], "종목명": list("ABCD"), "목표비중": [25] * 4})
보유 = {"1": {"수량": 40, "평균단가": 80}, "2": {"수량": 20, "평균단가": 100}, "3": {"수량": 20, "평균단가": 100}, "4": {"수량": 20, "평균단가": 100}}
가격 = {"1": 100, "2": 100, "3": 100, "4": 100}
p = pr.plan(목표, 보유, 0, 가격).set_index("종목코드")
check(p.loc["1", "구분"] == "매도" and p.loc["1", "수량"] == 15, f"40% → 25%로 매도 {p}")
check(p.loc["2", "구분"] == "매수" and p.loc["2", "수량"] == 5, "20% → 25%로 매수")
check(p.loc["1", "예상세금"] == round(20 * 15 * 0.154), "차익 × 15.4% (대략)")
보유2 = {k: {"수량": v, "평균단가": 100} for k, v in {"1": 26, "2": 25, "3": 25, "4": 24}.items()}
check((pr.plan(목표, 보유2, 0, 가격)["구분"] == "유지").all(), "±5%p 안이면 유지")

# ── Ch7 이평 지지선 백테스트
import ma_support_backtest as ms
c = [103.0] * 10 + [103.0] + [107.0] * 6
df = ohlc(c, lows=np.array([104.5] * 10 + [102.0] + [106.0] * 6), highs=np.array([105.0] * 11 + [109.0] + [108.0] * 5))
t = ms.backtest_line(df, 7)
check(len(t) >= 1 and t.iloc[0]["결과"] == "익절", f"터치 후 익절 {t}")

# ── Ch7 마법공식 랭킹
import magic_rank
fin = pd.DataFrame({"티커": ["A", "B", "C"], "EBIT": [10, 20, 5], "투하자본": [100, 100, 100], "시가총액": [100, 400, 50], "순차입금": [0, 0, 0]})
r = magic_rank.rank(fin)
check(list(r["티커"]) == ["A", "B", "C"] or list(r["티커"])[0] in ("A", "B"), "순위합")

# ── Ch7 성장주 조건
import growth_screener as gs
good = {"매출액": [1, 2, 3], "영업이익": [1, 2, 3], "당기순이익": [1, 2, 3], "자본총계": [10, 10, 10]}
bad = dict(good, 당기순이익=[-1, 2, 3])
check(gs.통과(good) and not gs.통과(bad), "성장주 3조건 + 흑자 필터")

# ── Ch7 배당 재투자
import schd_reinvest as sr
check(sr.판단(100, 180) == 80 and sr.판단(100, 120) == 0 and sr.판단(None, 500) == 0, "예수금 증가 감지")

# ── Ch7 매수 타점
import buy_targets as bts
ind = bts.지표(pd.Series([100.0] * 20))
어제까지 = pd.DataFrame({"date": pd.bdate_range("2026-10-01", periods=30), "close": 100.0})
check(ind["엔벨롭하단"] == 80 and bts.목표가(기준("이평선", 10), 어제까지) == 100
      and abs(bts.목표가(기준("엔벨롭 하단", 20, 20), 어제까지) - 80) < 1e-9, "타점 계산")

# ── Ch7 스크리닝 — 거래대금 순위대로
import tempfile
import screener
원래_call = screener.call
screener.call = lambda *a, **k: ({"t1463OutBlock1": [
    {"shcode": "5930", "hname": "가", "price": 100, "diff": "-1.0", "value": 900, "volume": 9},
    {"shcode": "000660", "hname": "나", "price": 200, "diff": "5.0", "value": 500, "volume": 2}]}, {})
r = screener.top_value("전체", 2)
screener.call = 원래_call
check(list(r["종목코드"]) == ["005930", "000660"] and list(r["거래대금순위"]) == [1, 2], "거래대금 순위대로 정렬")

# ── 관심종목: 종목명으로 종목코드 채우기
from webutil import 코드_채우기
명단 = {"삼성전자": "005930", "삼성전자우": "005935", "KODEX 200": "069500"}
쓴표 = pd.DataFrame({"종목코드": [None, "", None, "000660", None], "종목명": [" 삼성전자 ", "kodex200", "삼성", "내가 쓴 이름", None]})
채운표, 채움, 못찾음 = 코드_채우기(쓴표, 명단)
check(채움 == 2 and list(채운표["종목코드"][:2]) == ["005930", "069500"] and 채운표["종목명"][1] == "KODEX 200", "종목명으로 코드 채우기")
check(pd.isna(채운표["종목코드"][2]) and len(못찾음) == 1 and "삼성전자(005930)" in 못찾음[0], "비슷한 이름은 채우지 않고 후보만")
check(채운표["종목코드"][3] == "000660" and 채운표["종목명"][3] == "내가 쓴 이름", "직접 쓴 코드는 그대로")

# ── 바로가기가 가리키는 화면 파일이 모두 있는지
import re
화면들 = [f for f in (ROOT / "trading").rglob("*.py")]
링크 = {p for f in 화면들 for p in re.findall(r'"(pages/[^"]+\.py)"', f.read_text(encoding="utf-8"))}
check(링크 and all((ROOT / "trading" / p).exists() for p in 링크), f"바로가기 화면 파일 {링크}")

# ── Ch2 절 06 델타 관찰 (엑셀 v5와 같은 규칙) — 7일선 100, 익절 4%, 손절 5%
import observe_calc as oc
row = {"기준선 값": 100, "당일 저가": 99.5, "이후 최고가": 104, "이후 최저가": 98, "N일 후 종가": 101}
check(oc.judge(row, 0.0, 0.04, 0.05) == (True, "익절", 0.04), "델타 0: 저가 99.5 ≤ 100 체결 → 104 익절")
check(oc.judge(row, -0.01, 0.04, 0.05)[1] == "미체결", "델타 -1%: 매수가 99 < 저가 99.5 → 미체결")
check(oc.judge({**row, "이후 최저가": 94}, 0.0, 0.04, 0.05)[1] == "손절", "익절·손절 둘 다 닿으면 손절(기본)")
check(oc.judge({**row, "이후 최저가": 94}, 0.0, 0.04, 0.05, "익절")[1] == "익절", "'둘 다' 설정 = 익절")
r = oc.judge({**row, "이후 최고가": 102}, 0.0, 0.04, 0.05)
check(r[1] == "기간청산" and abs(r[2] - 0.01) < 1e-12, "익절·손절 없으면 N일 후 종가로 청산")
check(oc.judge({**row, "이후 최고가": 102, "N일 후 종가": None}, 0.0, 0.04, 0.05)[1] == "미정", "종가 없으면 미정")
df = pd.DataFrame([row, {**row, "당일 저가": 100.8, "이후 최고가": 102, "이후 최저가": 94}])
s0, s1 = oc.stats(df, 0.0, 0.04, 0.05), oc.stats(df, 0.01, 0.04, 0.05)
check(s0["체결"] == 1 and s1["체결"] == 2, "델타를 올리면 체결이 늘어난다")
check(s1["기간청산"] == 1 and s1["손절"] == 1, f"델타 +1%: 매수가 101 → 104는 익절(105.04) 못 닿음, 기간청산 {s1}")
check(s0["익절"] == 1 and s0["승률"] == 1.0, "델타 0: 1건 익절")
check(abs(s1["기대값"] - (s1["승률"] * s1["평균수익"] + (1 - s1["승률"]) * s1["평균손실"])) < 1e-12, "기대값 공식")
check(len(oc.compare(df, 0.04, 0.05)) == len(oc.DELTAS), "델타 비교표")

# 손절 기준: 장중 vs 종가 — 매수가 100, 손절 5% → 손절가 95
r2 = {"기준선 값": 100, "당일 저가": 99, "이후 최고가": 102, "이후 최저가": 94, "이후 최저 종가": 97, "N일 후 종가": 101}
check(oc.judge(r2, 0.0, 0.04, 0.05)[1:] == ("손절", -0.05), "장중: 저가 94가 95를 깼다 → 손절 −5%")
check(oc.judge(r2, 0.0, 0.04, 0.05, basis="종가")[1] == "기간청산", "종가: 최저 종가 97이면 버틴다 → 기간청산")
r3 = oc.judge({**r2, "이후 최저 종가": 93}, 0.0, 0.04, 0.05, basis="종가")
check(r3[1] == "손절" and abs(r3[2] + 0.07) < 1e-12, "종가: 93에 마감 → 그 종가에 손절 −7%")
r4 = oc.judge({**r2, "이후 최저 종가": None, "N일 후 종가": 94}, 0.0, 0.04, 0.05, basis="종가")
check(r4[1] == "손절" and abs(r4[2] + 0.06) < 1e-12, "종가: 최저 종가가 비면 N일 후 종가로 판단")

# ── 전략 성과 화면 계산
import report_calc as rc
s = rc.summarize(pd.Series([5, -3, 5, -3]))
check(s["매매수"] == 4 and s["승률(%)"] == 50.0 and s["손익비"] == 1.67 and s["기대값(%)"] == 1.0, f"성과 요약 {s}")
check(rc.summarize(pd.Series([], dtype=float))["매매수"] == 0, "빈 기록")

# ── 같은 종목의 매수 기준선은 엔진, 매수 타점, 지표 차트, 시세에서 같다 (가짜 시세로 화면을 직접 연다)
try:
    from streamlit.testing.v1 import AppTest
    import plotly  # noqa: F401
except ImportError:
    print("streamlit이나 plotly가 없어 화면 시험은 건너뛴다.")
else:
    import nav
    날짜 = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=300)
    종가 = pd.Series(np.round(10000 + 1500 * np.sin(np.arange(300) / 9) + np.arange(300) * 7.0), index=날짜)
    가짜일봉 = pd.DataFrame({"date": 날짜, "close": 종가.to_numpy()})
    get_price.get_daily = sp.get_daily = lambda code, n=150: 가짜일봉.tail(n).reset_index(drop=True)
    get_price.get_quote = lambda code: {"현재가": int(종가.iloc[-1]), "매도1호가": 0, "매수1호가": 0}
    get_price.get_current_price = lambda code: int(종가.iloc[-1])
    sys.modules["yfinance"].download = lambda t, **k: pd.DataFrame(
        {(칸, t): 종가 for 칸 in ("Open", "High", "Low", "Close", "Volume")})
    nav.이음 = lambda 이름: None                              # 화면 하나만 열면 메뉴 이동 링크를 만들 수 없다
    import streamlit
    streamlit.page_link = lambda *a, **k: None
    webutil.종목명단 = lambda: 명단                            # 네트워크 없이
    화면 = ROOT / "trading" / "pages"
    원래_HERE, 원래_WL = webutil.HERE, sp.WATCHLIST
    with tempfile.TemporaryDirectory() as d:
        webutil.HERE, sp.WATCHLIST = Path(d), Path(d) / "watchlist.csv"
        try:
            시험 = 예시.assign(목표수익률=[4, 8, 6], 손절률=[5, 3, 2])
            sp.save_watchlist(pd.concat([시험, 예시.head(1).assign(종목코드="000060", 종목명="육십일선", 기간=60)], ignore_index=True))
            wl = sp.load_watchlist()
            엔진 = {c: round(v[1]) for c, v in sp.prepare_lines(wl).items()}
            check(len(set(엔진.values())) == 4, f"네 종목의 기준선이 서로 다르다 {엔진}")

            a = AppTest.from_file(str(화면 / "6_매수타점.py"), default_timeout=40).run()
            표 = a.dataframe[0].value
            check(not a.exception and 표["매수기준"].tolist() == ["20일선", "10일선", "엔벨롭 하단 (20일선 -20%)", "60일선"]
                  and 표["매수목표가"].isna().all(), "매수 타점: 계산 전에도 목록이 보이고 가격만 비어 있다")
            a.button[0].click().run()
            표 = a.dataframe[0].value.set_index("종목코드")
            check(not a.exception and 표["매수목표가"].astype(int).to_dict() == 엔진, f"매수 타점 = 엔진 {표['매수목표가'].to_dict()} {엔진}")
            check(abs(표.loc["000660", "손절가"] - 엔진["000660"] * 0.97) < 1 and abs(표.loc["000660", "익절가"] - 엔진["000660"] * 1.08) < 1,
                  "손절가·익절가는 종목에 적은 값으로")
            sp.save_watchlist(wl.assign(기간=[15, 10, 20, 60]))
            표 = a.run().dataframe[0].value.set_index("종목코드")
            check(pd.isna(표.loc["005930", "매수목표가"]) and 표.loc["000660", "매수목표가"] == 엔진["000660"], "기간을 바꾼 종목은 옛 가격을 보여 주지 않는다")
            sp.save_watchlist(wl)

            a = AppTest.from_file(str(화면 / "시세.py"), default_timeout=40).run()
            표 = a.dataframe[0].value.set_index("종목코드")
            check(not a.exception and 표["매수 기준선"].round().astype(int).to_dict() == 엔진, "시세 = 엔진")

            a = AppTest.from_file(str(화면 / "4_지표차트.py"), default_timeout=40).run()
            for code in wl["종목코드"]:
                a.selectbox[0].set_value(code).run()
                근거 = a.dataframe[0].value["근거"].tolist()
                check(not a.exception and any(f"기준선 {엔진[code]:,}" in x for x in 근거), f"지표 차트 = 엔진 {code} {근거}")

            # 숫자가 빈 종목이 섞여도 화면이 멈추지 않고 무엇을 넣어야 하는지 알린다. 나머지 종목은 그대로 계산한다
            sp.save_watchlist(pd.concat([wl, 빈종목], ignore_index=True))
            for 파일 in ("6_매수타점.py", "시세.py", "4_지표차트.py", "관심종목.py"):
                a = AppTest.from_file(str(화면 / 파일), default_timeout=40).run()
                if 파일 == "6_매수타점.py":
                    a.button[0].click().run()
                if 파일 == "4_지표차트.py":
                    a.selectbox[0].set_value("000005").run()
                check(not a.exception and any("기간(일)" in x.value for x in a.warning), f"{파일}: 빈칸 안내 {a.exception}")
            sp.save_watchlist(wl)
            check(webutil.관심종목에_추가(pd.DataFrame({"종목코드": ["000007", "005930"], "종목명": ["새것", "이미"]})) == 1
                  and sp.load_watchlist().iloc[-1][list(sp.숫자칸_이름)].isna().all(), "스크리닝에서 추가하면 종목만 넣고 숫자는 비워 둔다")
            sp.save_watchlist(wl)

            # 리밸런싱·배당 화면: 계획표와 수량 계산까지만. 어느 화면에도 주문 버튼이 없다 (가짜 응답)
            원래_화면 = webutil.CH08, lo.get_us_balance, lo.get_us_price, sr.STATE, gh.get_holdings
            누름 = lambda a, 이름: next(x for x in a.button if x.label == 이름).click().run()
            try:
                webutil.CH08 = Path(d)
                shutil.copy(CH07 / "target_weights.csv", d)
                (Path(d) / "magic_ranking.csv").write_text("티커\nA\nB\n", encoding="utf-8")
                lo.get_us_price, lo.get_us_balance = (lambda t: 10.0), (lambda: None)
                for 파일, 누를것 in (("7_리밸런싱.py", "올해 명단과 비교하기"), ("8_배당.py", "오늘 예수금 확인")):
                    a = AppTest.from_file(str(화면 / 파일), default_timeout=40).run()
                    if 파일 == "7_리밸런싱.py":
                        칸 = next(x for x in a.number_input if "상위 몇 종목" in x.label)
                        check(칸.value is None and a.button(key="mp").disabled, "리밸런싱: 종목 수를 넣기 전에는 비교 버튼이 꺼져 있다")
                        칸.set_value(2).run()
                    누름(a, 누를것)
                    check(not a.exception and any(lo.해외안내 in e.value for e in a.error), f"{파일}: 해외주식 안내 {a.exception}")
                lo.get_us_balance = lambda: 해외잔고(0.0, A=20)
                a = AppTest.from_file(str(화면 / "7_리밸런싱.py"), default_timeout=40).run()
                next(x for x in a.toggle if "같은 금액" in x.label).set_value(True).run()
                상위칸 = lambda n: next(x for x in a.number_input if "상위 몇 종목" in x.label).set_value(n).run()
                상위칸(1)
                a.button(key="mp").click().run()
                check(set(a.session_state["mp_plan"][0]["티커"]) == {"A"}, "화면에 넣은 수만큼만 명단으로 본다")
                상위칸(2)
                check("mp_plan" not in a.session_state, "종목 수를 바꾸면 전에 만든 계획표를 지운다")
                a.button(key="mp").click().run()
                check(not a.exception and "mp_plan" in a.session_state and any("계산 예시다" in x.value for x in a.info), f"마법공식 계획표 {a.exception}")
                lo.get_us_price = lambda t: None if t == "A" else 10.0
                a.button(key="mp").click().run()
                check(not a.exception and "mp_plan" not in a.session_state and any("종목이 있다: A." in e.value for e in a.error),
                      f"가격이 없으면 전에 만든 계획표를 지운다 {a.exception}")
                gh.get_holdings = lambda: {"추정D2예수금": 10_000_000, "보유종목": []}
                a.button(key="pp").click().run()
                check(not a.exception and "pp_plan" in a.session_state and any("계산 예시다" in x.value for x in a.info), f"영구포트폴리오 계획표 {a.exception}")

                sr.STATE = Path(d) / "schd_cash.json"
                lo.get_us_balance = lambda: 해외잔고(200.0)
                for 가격 in (25.0, None):
                    sr.STATE.write_text('{"cash": 100}')
                    lo.get_us_price = lambda t: 가격
                    a = AppTest.from_file(str(화면 / "8_배당.py"), default_timeout=40).run()
                    누름(a, "오늘 예수금 확인")
                    check(not a.exception and any("SCHD 4주" in x.value for x in a.success) == bool(가격) and bool(a.error) == (not 가격)
                          and json.loads(sr.STATE.read_text())["cash"] == 100, f"배당 화면 {가격}: 보기만 해서는 저장하지 않는다 {a.exception}")
                    누름(a, "오늘 예수금을 기준으로 저장")
                    check(not a.exception and json.loads(sr.STATE.read_text())["cash"] == 200.0, f"배당 화면: 누르면 저장 {a.exception}")

                (Path(d) / "magic_ranking.csv").unlink()
                # 퀀트·스크리닝: 조건을 넣기 전에는 계산 버튼이 꺼져 있다
                for 파일, 이름들 in (("0_퀀트.py", ["조건대로 계산"]), ("1_스크리닝.py", ["오늘 스크리닝 실행", "조건대로 찾기"])):
                    a = AppTest.from_file(str(화면 / 파일), default_timeout=40).run()
                    check(not a.exception and all(next(x for x in a.button if x.label == n).disabled for n in 이름들)
                          and any("추천 목록이 아니다" in x.value for x in a.info), f"{파일}: 조건을 넣어야 계산한다 {a.exception}")
                    a.number_input[0].set_value(5).run()
                    check(not a.exception and not next(x for x in a.button if x.label == 이름들[0]).disabled, f"{파일}: 종목 수를 넣으면 눌린다")

                # 모든 화면에 주문·청산·취소 버튼이 없다
                gh.get_holdings = lambda: {"추정순자산": 0, "평가금액": 0, "평가손익": 0, "실현손익": 0, "추정D2예수금": 0, "보유종목": []}
                for 파일 in sorted(화면.glob("*.py")):
                    a = AppTest.from_file(str(파일), default_timeout=60).run()
                    이름들 = [x.label for x in a.button]
                    check(not a.exception and not any(w in n for n in 이름들 for w in ("주문", "청산", "취소", "매도", "매매 시작"))
                          and not any("매수" in n and "계산" not in n for n in 이름들), f"{파일.name}: {이름들} {a.exception}")
            finally:
                webutil.CH08, lo.get_us_balance, lo.get_us_price, sr.STATE, gh.get_holdings = 원래_화면

            # 조건 지켜보기 시작·중지 (main.py 대신 아무 일도 하지 않는 가짜를 켠다)
            켠것 = []

            def 가짜실행(명령, **k):
                켠것.append(명령)
                return types.SimpleNamespace(pid=1, poll=lambda: None, terminate=lambda: None)
            원래들 = subprocess.Popen, gh.get_holdings, os.environ.get("RUN_MODE"), os.environ.get("DASHBOARD_PASSWORD")
            subprocess.Popen = 가짜실행
            gh.get_holdings = lambda: None
            os.environ["RUN_MODE"], os.environ["DASHBOARD_PASSWORD"] = "local", ""
            단추 = lambda a: next(b for b in a.button if b.label == "조건 지켜보기 시작")
            try:
                a = AppTest.from_file(str(화면 / "계좌.py"), default_timeout=40).run()
                check(not a.exception and not 켠것 and any("주문은 내지 않는다" in x.value for x in a.info), f"주문하지 않는다고 적혀 있다 {a.exception}")
                단추(a).click().run()
                check(len(켠것) == 1 and 켠것[0][-1] == "main.py" and 단추(a).disabled, "한 번 켜면 다시 눌리지 않는다")
                누름(a, "지켜보기 중지")
                check(not 단추(a).disabled and len(켠것) == 1, "멈추면 다시 켤 수 있다")
            finally:
                subprocess.Popen, gh.get_holdings = 원래들[:2]
                for 이름, 값 in zip(("RUN_MODE", "DASHBOARD_PASSWORD"), 원래들[2:]):
                    os.environ.pop(이름, None)
                    if 값 is not None:
                        os.environ[이름] = 값
        finally:
            webutil.HERE, sp.WATCHLIST = 원래_HERE, 원래_WL

# ── 크론탭: 끄는 줄이 켜는 줄의 명령을 찾아야 한다
import re
켜기, 끄기 = [x for x in (ROOT / "ch09_server" / "crontab.txt").read_text(encoding="utf-8").splitlines() if x[:1].isdigit()]
check(re.search(re.search(r'pkill -f "(.+?)"', 끄기).group(1), 켜기.split("&&")[1].split(">>")[0]), "크론탭 종료 줄이 엔진을 찾는다")

print(f"전부 통과 ({ok}개)")
