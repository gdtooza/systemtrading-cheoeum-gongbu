# Chapter 5 절 04 — 이동평균선
# 프롬프트: "yfinance로 삼성전자 3개월 데이터 받아서 5일, 20일 이동평균선 계산하고 출력하는 코드 짜줘."
import yfinance as yf

df = yf.download("005930.KS", period="3mo", progress=False, auto_adjust=False)
df.columns = df.columns.get_level_values(0)

df["MA5"] = df["Close"].rolling(5).mean()
df["MA20"] = df["Close"].rolling(20).mean()
print(df[["Close", "MA5", "MA20"]].tail(10).round(0))
