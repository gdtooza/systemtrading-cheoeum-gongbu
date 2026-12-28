# Chapter 5 절 05 — pandas
# 프롬프트: "yfinance로 삼성전자 한 달 데이터 받아서 pandas DataFrame으로 만들고, 종가와 거래량만 출력하는 코드 짜줘."
import yfinance as yf

df = yf.download("005930.KS", period="1mo", progress=False, auto_adjust=False)
df.columns = df.columns.get_level_values(0)
print(df[["Close", "Volume"]])
