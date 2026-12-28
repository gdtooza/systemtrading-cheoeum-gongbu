# Chapter 5 절 03 — if문
# 프롬프트: "현재가가 7일 이동평균선 보다 하락했을 때 매수 신호를 출력하는 코드 짜줘. yfinance로 삼성전자 데이터 받아와."
import yfinance as yf

df = yf.download("005930.KS", period="2mo", progress=False, auto_adjust=False)
df.columns = df.columns.get_level_values(0)

현재가 = float(df["Close"].iloc[-1])
이평7 = float(df["Close"].iloc[-8:-1].mean())   # 전날까지 7일 종가 평균 (오늘 가격은 빼고 계산)

print(f"현재가 {현재가:,.0f} / 7일선 {이평7:,.0f}")
if 현재가 <= 이평7:
    print("매수 신호: 7일선 아래로 내려왔다")
else:
    print("신호 없음")
