# Chapter 6 절 03 — 폴링
# 프롬프트: "watchlist.csv 종목코드를 읽어서, 현재가를 반복 조회하는 루프를 짜줘. 종목마다 1초 쉬어."
import time
from datetime import datetime

import pandas as pd

from disclaimer import 빈_관심종목
from get_price import get_current_price

wl = pd.read_csv("watchlist.csv", dtype={"종목코드": str})
if wl.empty:
    raise SystemExit(빈_관심종목 + " (watchlist.csv · 예시는 watchlist_example.csv)")
print("Ctrl+C로 멈춘다.")
try:
    while True:
        for _, r in wl.iterrows():
            가격 = get_current_price(r["종목코드"])
            if 가격 is None:
                continue                      # 응답이 비면 건너뛴다
            print(f"{datetime.now():%H:%M:%S} {r['종목명']}({r['종목코드']}) {가격:,}원")
            time.sleep(1)
except KeyboardInterrupt:
    print("종료")
