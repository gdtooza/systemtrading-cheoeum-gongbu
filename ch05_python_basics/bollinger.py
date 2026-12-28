# Chapter 5 절 04 — 볼린저밴드
# 프롬프트: "yfinance로 삼성전자 3개월 데이터 받아서 볼린저밴드 상단·중간·하단 계산하고 출력하는 코드 짜줘.
#           기간은 20일, 표준편차 배수는 2로 해줘."
import yfinance as yf

기간, 배수 = 20, 2

df = yf.download("005930.KS", period="3mo", progress=False, auto_adjust=False)
df.columns = df.columns.get_level_values(0)

중간 = df["Close"].rolling(기간).mean()
표준편차 = df["Close"].rolling(기간).std()
df["BB상단"] = 중간 + 배수 * 표준편차
df["BB중간"] = 중간
df["BB하단"] = 중간 - 배수 * 표준편차
print(df[["Close", "BB상단", "BB중간", "BB하단"]].tail(10).round(0))
