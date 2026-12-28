# Chapter 7 절 06 — 월간 리포트
# 프롬프트: "trade_log.csv에서 이번 달 전략별 매매 횟수, 승률, 평균 수익률, 총 수익금 계산해서 월간 리포트 만들어줘."
import sys
from datetime import date
from pathlib import Path

import pandas as pd

경로 = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "trading" / "trade_log.csv"
월 = sys.argv[2] if len(sys.argv) > 2 else date.today().strftime("%Y-%m")

df = pd.read_csv(경로, dtype={"종목코드": str})
이번달 = df[df["날짜"].astype(str).str.startswith(월)]
if 이번달.empty:
    raise SystemExit(f"{월} 매매 기록이 없다.")
리포트 = 이번달.groupby("매수조건").agg(
    매매횟수=("수익률", "size"),
    승률=("수익률", lambda r: round((r > 0).mean() * 100, 1)),
    평균수익률=("수익률", lambda r: round(r.mean(), 2)),
    총수익금=("수익금", "sum"),
).sort_values("총수익금", ascending=False)
print(f"=== {월} 월간 리포트 ===")
print(리포트.to_string())
print(f"\n합계: {len(이번달)}회, 총 수익금 {이번달['수익금'].sum():,.0f}원")
리포트.to_csv(f"monthly_report_{월}.csv", encoding="utf-8-sig")
