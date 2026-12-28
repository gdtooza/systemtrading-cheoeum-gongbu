# Chapter 5 절 04 — 엔벨롭
# 프롬프트: "yfinance로 삼성전자 3개월 데이터 받아서 20일 이동평균선과 엔벨롭 상단·하단(6%)을 계산하고 출력하는 코드 짜줘."
import yfinance as yf

기간, 폭 = 20, 0.06      # Envelope(20, 6)

df = yf.download("005930.KS", period="3mo", progress=False, auto_adjust=False)
df.columns = df.columns.get_level_values(0)

df["MA20"] = df["Close"].rolling(기간).mean()
df["엔벨롭상단"] = df["MA20"] * (1 + 폭)
df["엔벨롭하단"] = df["MA20"] * (1 - 폭)
print(df[["Close", "MA20", "엔벨롭상단", "엔벨롭하단"]].tail(10).round(0))
