# Chapter 5 절 01 — 첫 코드 실행
# 프롬프트: "yfinance로 삼성전자 최근 5일 종가를 가져와서 출력하는 코드 짜줘. 파일명은 hello.py로 저장해줘"
import yfinance as yf

df = yf.download("005930.KS", period="5d", progress=False, auto_adjust=False)
print(df["Close"])
