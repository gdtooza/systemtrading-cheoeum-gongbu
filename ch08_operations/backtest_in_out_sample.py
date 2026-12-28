# Chapter 8 절 05 — 과최적화 점검
# 프롬프트: "백테스트 기간을 In-Sample(2020~2023)과 Out-of-Sample(2024~2025)로 나눠서 각각 결과를 보여주는 코드 짜줘."
# Chapter 8 절 04: "백테스트 코드에 매수·매도 수수료 0.015%, 매도 시 증권거래세 0.20% 반영해줘." → 비용 반영해서 돌린다.
#
# 규칙은 Chapter 5의 5일선 돌파 백테스트 그대로. In-Sample에서 기대값이 높게 나오고 Out-of-Sample에서 무너지면 과최적화를 의심한다.
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "ch05_python_basics"))
from backtest_ma5 import FEE, TAX, get_data, run_backtest, summarize   # noqa: E402

티커 = sys.argv[1] if len(sys.argv) > 1 else "005930.KS"
df = get_data(티커, start="2019-11-01", end="2026-01-01")      # 5일선 계산용으로 조금 앞부터

구간 = {"In-Sample (2020~2023)": ("2020-01-01", "2023-12-31"),
      "Out-of-Sample (2024~2025)": ("2024-01-01", "2025-12-31")}
결과 = {}
trades = run_backtest(df, FEE, TAX)
trades["매수일"] = pd.to_datetime(trades["매수일"])
for 이름, (s, e) in 구간.items():
    t = trades[(trades["매수일"] >= s) & (trades["매수일"] <= e)]
    결과[이름] = summarize(t)
print(f"{티커} — 수수료 {FEE*100:.3f}% · 거래세 {TAX*100:.2f}% 반영")
print(pd.DataFrame(결과).T.to_string())
print("과거 성과는 미래 수익을 보장하지 않는다.")
