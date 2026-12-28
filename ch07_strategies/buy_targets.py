# Chapter 7 사례 ② — 매수 타점 계산기 (장 끝난 뒤 저녁에 돌린다)
# 프롬프트: "관심종목 CSV(종목코드, 종목명, 매수전략)를 읽어서, 종목마다 LS증권 API(t8451, 일봉)로 최근 150일 일봉을 받아와줘.
#           각 종목의 오늘 기준 지표를 계산해줘 — 7일·15일·20일 이동평균선, 20일 엔벨롭 하단(20일선 −20% 부근).
#           매수전략 칸에 적힌 방식(예: '7일선', '엔벨롭하단')에 따라 매수 목표가를 정하고, 손절가(−5%)와 익절가(+4%)도 같이 계산해줘.
#           결과를 buy_targets.csv에 종목별로 한 줄씩 저장해줘. 종목코드는 문자열로 읽고, API 호출 사이에 1초씩 쉬어줘."
# 관심종목은 trading/watchlist.csv의 매수기준·기간·엔벨롭폭 칸을 읽고, 매수 목표가는 전략 엔진과 같은 함수(매수_기준선)로 계산한다.
# 손절가·익절가는 종목마다 적은 손절률·목표수익률로 계산한다. 빈 칸이 있는 종목은 계산하지 않고 무엇을 넣어야 하는지 알린다.
# 일목 기준선, ATR까지 넣고 싶으면 아래 지표 함수에 한 줄씩 더하면 된다.
import time

import pandas as pd

import _path  # noqa: F401
from get_price import get_daily
from strategy_pullback import load_watchlist, 기준_이름, 기준_칸, 끝난_날만, 매수_기준선, 빈칸_안내, 빈칸

엔벨롭 = 0.20


def 지표(close: pd.Series) -> dict:
    """오늘까지의 종가로 계산 → 내일의 기준선"""
    ma7, ma15, ma20 = (close.tail(n).mean() for n in (7, 15, 20))
    return {"7일선": ma7, "15일선": ma15, "20일선": ma20, "엔벨롭하단": ma20 * (1 - 엔벨롭)}


def 목표가(관심: pd.Series, 일봉: pd.DataFrame) -> float | None:
    """관심종목 한 줄에 적힌 매수기준으로 구한 매수 목표가. 엔진이 쓰는 기준선과 같다."""
    return 매수_기준선(관심, 일봉)


if __name__ == "__main__":
    from disclaimer import 빈_관심종목
    wl = load_watchlist()
    if wl.empty:
        raise SystemExit(빈_관심종목 + " (trading/watchlist.csv · 예시는 watchlist_example.csv)")
    rows = []
    쓰는칸 = (*기준_칸, "목표수익률", "손절률")
    for 줄 in 빈칸_안내(wl, 쓰는칸):
        print(줄)
    for _, r in wl.iterrows():
        if 빈칸(r, 쓰는칸):
            continue
        d = 끝난_날만(get_daily(r["종목코드"], 260))
        time.sleep(1)
        if d.empty or len(d) < 20:
            print(f"{r['종목명']}: 일봉 부족, 건너뜀")
            continue
        ind = 지표(d["close"].astype(float))
        buy = 목표가(r, d)
        if buy is None:
            print(f"{r['종목명']}: {기준_이름(r)} — 매수 목표가를 구하지 못했다")
            continue
        rows.append({"종목코드": r["종목코드"], "종목명": r["종목명"], "매수전략": 기준_이름(r),
                     "기준일": d["date"].iloc[-1].strftime("%Y-%m-%d"), "종가": d["close"].iloc[-1],
                     **{k: round(v) for k, v in ind.items()},
                     "매수목표가": round(buy), "손절가": round(buy * (1 - r["손절률"] / 100)), "익절가": round(buy * (1 + r["목표수익률"] / 100))})
    out = pd.DataFrame(rows)
    out.to_csv("buy_targets.csv", index=False, encoding="utf-8-sig")
    print(out.to_string(index=False))
    print("목표가·손절가·익절가는 당신이 넣은 종목과 숫자로 계산한 예시다. 매수·매도 추천이 아니다.")
