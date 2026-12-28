# Chapter 6 절 06 — 전략별 성과
# 프롬프트: "trade_log.csv에서 전략별 승률, 평균 수익률, 기대값 계산해줘."
import pandas as pd

from disclaimer import 빈_매매기록

df = pd.read_csv("trade_log.csv", dtype={"종목코드": str})
if df.empty:
    raise SystemExit(빈_매매기록 + " (trade_log.csv · 예시는 trade_log_example.csv)")
rows = []
for 전략, g in df.groupby("매수조건"):
    r = g["수익률"].astype(float)
    승률 = (r > 0).mean()
    평균수익 = r[r > 0].mean() if (r > 0).any() else 0
    평균손실 = r[r < 0].mean() if (r < 0).any() else 0
    rows.append({"전략": 전략, "매매수": len(r), "승률(%)": round(승률 * 100, 1),
                 "평균수익률(%)": round(r.mean(), 2),
                 "기대값(%)": round(승률 * 평균수익 + (1 - 승률) * 평균손실, 2)})
print(pd.DataFrame(rows).sort_values("기대값(%)", ascending=False).to_string(index=False))
