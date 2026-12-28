# Chapter 5 절 03 — if문
# 프롬프트: "현재가가 최근 20일 고가를 돌파하면 매수 신호를 출력하는 코드 짜줘. yfinance로 데이터 받아와."
import yfinance as yf

티커 = "005930.KS"
df = yf.download(티커, period="3mo", progress=False, auto_adjust=False)
df.columns = df.columns.get_level_values(0)   # yfinance 다중 열 이름 정리

현재가 = float(df["Close"].iloc[-1])          # 장중이면 지금 가격, 장 마감 후면 오늘 종가
최근20일고가 = float(df["High"].iloc[-21:-1].max())   # 오늘을 뺀 직전 20일

print(f"종목: 삼성전자 ({티커})")
print(f"기준일: {df.index[-1]:%Y-%m-%d}")
print(f"현재가(종가): {현재가:,.0f}원")
print(f"최근 20일 고가: {최근20일고가:,.0f}원")
if 현재가 > 최근20일고가:
    print("→ 매수 신호 (20일 고가 돌파)")
else:
    print("→ 매수 신호 없음")
