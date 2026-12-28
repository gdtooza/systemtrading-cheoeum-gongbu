# Chapter 7 사례 ③ — 배당 이력 확인 (변형 2의 배당 성장률)
# 부록 D 64번: "yfinance로 SCHD의 최근 5년 배당 이력을 받아서 매년 배당이 증가했는지 확인하는 코드 짜줘."
import sys
from datetime import date

import yfinance as yf

티커 = sys.argv[1] if len(sys.argv) > 1 else "SCHD"
div = yf.Ticker(티커).dividends            # 날짜별 주당 배당금
올해 = date.today().year
연간 = div.groupby(div.index.year).sum()
연간 = 연간[(연간.index >= 올해 - 5) & (연간.index < 올해)]   # 다 끝난 해만, 최근 5년
print(연간.round(4).to_string())
증가 = all(b > a for a, b in zip(연간.values, 연간.values[1:]))
print(f"\n{티커}: 최근 {len(연간)}년 매년 배당 증가 → {'예' if 증가 else '아니오'}")
if len(연간) >= 2:
    cagr = (연간.iloc[-1] / 연간.iloc[0]) ** (1 / (len(연간) - 1)) - 1
    print(f"연평균 배당 성장률 {cagr * 100:.1f}%")
