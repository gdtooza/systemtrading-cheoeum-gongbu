# Chapter 5 절 02
# 프롬프트: "watchlist.csv에서 매수조건이 '7일선'이고 매수상태가 대기 중인 종목만 골라서 출력하는 코드 짜줘."
import pandas as pd

df = pd.read_csv("watchlist.csv", dtype={"종목코드": str})
대상 = df[(df["매수조건"] == "7일선") & (df["매수상태"] == "대기")]
print(대상)
