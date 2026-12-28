# Chapter 7 사례 ④ — 마법공식 4단계: 상위 종목 매수 (연 1회, 처음 시작할 때)
# 프롬프트: "magic_ranking.csv의 상위 30개 종목을 균등 비중으로 매수하는 코드 짜줘. LS증권 REST API 사용.
#           이미 보유 중인 종목은 제외. 파일명은 magic_buy.py로 저장해줘. 연 1회 실행."
# 저장소 코드는 살 수량을 계산해 보여 주는 데까지만 한다. 주문하지 않는다.
# 다음 해부터는 magic_rebalance.py(빠진 종목 매도 · 새 종목 매수 계획표)를 쓴다.
import math
import sys
import time

import pandas as pd

from ls_overseas import get_us_balance, get_us_price, 해외안내
from disclaimer import 계산예시      # ls_overseas가 trading 폴더를 찾을 수 있게 해 둔 뒤에 불러온다
from magic_rebalance import 상위N   # 몇 종목을 살까. 바꾸려면 magic_rebalance.py에서 한 번만 고친다

명단 = pd.read_csv("magic_ranking.csv")["티커"].astype(str).head(상위N).tolist()
bal = get_us_balance()
if bal is None:
    sys.exit(f"해외 잔고 조회 실패. {해외안내}")
보유 = {x["티커"] for x in bal["보유종목"]}
살것 = [t for t in 명단 if t not in 보유]
if not 살것:
    sys.exit("살 종목이 없다(이미 다 보유).")
종목당 = bal["외화주문가능금액"] / len(살것)
계획 = []
for t in 살것:
    p = get_us_price(t)
    time.sleep(0.2)
    if p:
        계획.append((t, math.floor(종목당 / p), p))
for t, q, p in 계획:
    print(f"{t:6s} {q:4d}주 × ${p:,.2f}")
print(f"{len(계획)}종목, 종목당 약 ${종목당:,.0f}. {계산예시}")
