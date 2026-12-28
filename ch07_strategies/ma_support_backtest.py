# Chapter 7 사례 ② — 7일선 vs 15일선, 어느 쪽이 지지선 역할을 더 잘 하나
# 프롬프트: "특정 종목에서 7일 이평선과 15일 이평선 중 지지선 역할을 더 잘 하는 쪽이 어느 건지 백테스트로 확인하는 코드 짜줘.
#           yfinance로 데이터 받아와."
# 규칙: 저가가 이평선(전날까지 종가 평균) × (1 + 부근) 아래로 처음 내려온 날, 이평선 × (1 + 부근) 가격에 산다.
#       그 뒤 보유기간 안에 +익절%에 먼저 닿으면 익절, −손절%에 먼저 닿으면 손절, 둘 다 아니면 마지막 날 종가.
#       같은 날 고가·저가가 둘 다 닿으면 손절로 친다(보수적).
import sys

import pandas as pd

부근, 익절, 손절, 보유기간 = 0.01, 0.04, 0.05, 5


def backtest_line(df: pd.DataFrame, n: int) -> pd.DataFrame:
    line = df["Close"].rolling(n).mean().shift(1)            # 전날까지 n일 평균 → 미래 정보 없음
    buy_px = line * (1 + 부근)
    touch = df["Low"] <= buy_px
    first = touch & ~touch.shift(1, fill_value=False)        # 연속 터치는 첫날만
    trades = []
    idx = list(df.index)
    for i in range(len(idx)):
        if not first.iloc[i] or pd.isna(buy_px.iloc[i]):
            continue
        진입 = float(buy_px.iloc[i])
        결과, 수익률 = None, None
        for j in range(i + 1, min(i + 1 + 보유기간, len(idx))):
            hi, lo = df["High"].iloc[j], df["Low"].iloc[j]
            if lo <= 진입 * (1 - 손절):
                결과, 수익률 = "손절", -손절
                break
            if hi >= 진입 * (1 + 익절):
                결과, 수익률 = "익절", 익절
                break
        if 결과 is None:
            끝 = min(i + 보유기간, len(idx) - 1)
            if 끝 == i:
                continue
            결과, 수익률 = "기간청산", float(df["Close"].iloc[끝]) / 진입 - 1
        trades.append({"날짜": idx[i], "매수가": 진입, "결과": 결과, "수익률": 수익률})
    return pd.DataFrame(trades)


def 요약(t: pd.DataFrame) -> dict:
    if t.empty:
        return {"매매수": 0}
    r = t["수익률"]
    승률 = (r > 0).mean()
    평균수익 = r[r > 0].mean() if (r > 0).any() else 0
    평균손실 = r[r < 0].mean() if (r < 0).any() else 0
    return {"매매수": len(r), "승률(%)": round(승률 * 100, 1), "평균수익률(%)": round(r.mean() * 100, 2),
            "기대값(%)": round((승률 * 평균수익 + (1 - 승률) * 평균손실) * 100, 2),
            "누적(%)": round(((1 + r).prod() - 1) * 100, 1)}


if __name__ == "__main__":
    import yfinance as yf
    티커 = sys.argv[1] if len(sys.argv) > 1 else "005930.KS"
    df = yf.download(티커, period="3y", progress=False, auto_adjust=False)
    df.columns = df.columns.get_level_values(0)
    결과 = {f"{n}일선": 요약(backtest_line(df, n)) for n in (7, 15)}
    print(pd.DataFrame(결과).T.to_string())
    높은쪽 = max(결과, key=lambda k: 결과[k].get("기대값(%)", -999))
    print(f"\n{티커}는 이 기간에는 {높은쪽}의 기대값이 더 높게 나왔다. (표본 수도 같이 보자)")
    print("과거 성과는 미래 수익을 보장하지 않는다.")
