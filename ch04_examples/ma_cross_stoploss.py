# Chapter 4 절 03 — 조건을 숫자로 말한 예시
# 프롬프트: "5일 이동평균선이 20일을 위로 돌파하면 시장가로 매수하고, 매수가 대비 3% 하락하면 손절하는 코드 짜줘."
# 이 파일은 '신호'만 판단해 출력한다. 주문 코드는 저장소에 없다. Chapter 6을 보며 직접 만든다.
import yfinance as yf

티커 = "005930.KS"
보유중 = False          # 실전에서는 잔고 조회(get_holdings)로 확인한다
매수가 = None
손절률 = 0.03

df = yf.download(티커, period="3mo", progress=False, auto_adjust=False)
df.columns = df.columns.get_level_values(0)
df["MA5"] = df["Close"].rolling(5).mean()
df["MA20"] = df["Close"].rolling(20).mean()
오늘, 어제 = df.iloc[-1], df.iloc[-2]
현재가 = float(오늘["Close"])

if not 보유중:
    if 어제["MA5"] <= 어제["MA20"] and 오늘["MA5"] > 오늘["MA20"]:
        print(f"매수 신호: 5일선이 20일선을 위로 돌파 → 시장가 매수 (현재가 {현재가:,.0f})")
    else:
        print("매수 신호 없음")
else:
    if 현재가 <= 매수가 * (1 - 손절률):
        print(f"손절 신호: 매수가 {매수가:,.0f} 대비 3% 하락 → 시장가 매도")
    else:
        print("보유 유지")
