# Chapter 7 사례 ④ — 마법공식 3단계: 전체 종목 재무 수집 (이어받기)
# 프롬프트: "magic_universe.csv에서 티커를 하나씩 읽어서, get_financials(티커)로 재무를 받아 저장하는 코드 짜줘.
#           종목당 1초 대기, 500종목마다 진행 상황 출력. 결과를 magic_financials.csv로 저장. 이미 받은 종목은 건너뛰게 이어받기 기능도 넣어줘."
import time
from pathlib import Path

import pandas as pd

from get_financials import get_financials

OUT = Path("magic_financials.csv")
univ = pd.read_csv("magic_universe.csv")
받은 = set(pd.read_csv(OUT)["티커"]) if OUT.exists() else set()
남은 = [t for t in univ["티커"] if t not in 받은]
print(f"전체 {len(univ)} / 이미 받은 {len(받은)} / 남은 {len(남은)}")

for i, 티커 in enumerate(남은, 1):
    try:
        row = get_financials(티커)
    except Exception as e:
        row = {"티커": 티커, "부족한항목": f"에러:{type(e).__name__}"}
    pd.DataFrame([row]).to_csv(OUT, mode="a", header=not OUT.exists(), index=False, encoding="utf-8-sig")
    if i % 500 == 0:
        print(f"{i}/{len(남은)} 진행")
    time.sleep(1)
print("끝 → magic_financials.csv (중간에 끊겨도 다시 돌리면 이어서 받는다)")
