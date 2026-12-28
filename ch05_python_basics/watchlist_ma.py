# Chapter 5 절 05 — pandas
# 프롬프트: "watchlist.csv에서 종목코드 목록을 읽어서, 각 종목의 한 달 데이터를 yfinance로 받아오고,
#           오늘의 5일·20일 이동평균선을 계산해서 출력하는 코드 짜줘. 열 이름은 한글로 바꿔줘."
# 이어서: "위 코드에서 5일이평이 20일이평을 위로 돌파한 종목만 골라서 출력하는 조건 추가해줘."
import time
import pandas as pd
import yfinance as yf

wl = pd.read_csv("watchlist.csv", dtype={"종목코드": str})
rows = []
for _, 종목 in wl.iterrows():
    티커 = 종목["종목코드"] + ".KS"   # 코스피 .KS / 코스닥 .KQ
    # 20일선을 계산하려면 한 달(약 20거래일)보다 조금 넉넉히 받는다
    df = yf.download(티커, period="2mo", progress=False, auto_adjust=False)
    if df.empty:
        티커 = 종목["종목코드"] + ".KQ"
        df = yf.download(티커, period="2mo", progress=False, auto_adjust=False)
    if df.empty:
        print(f"{종목['종목명']}: 데이터 없음, 건너뜀")
        continue
    df.columns = df.columns.get_level_values(0)
    df["5일이동평균"] = df["Close"].rolling(5).mean()
    df["20일이동평균"] = df["Close"].rolling(20).mean()
    오늘, 어제 = df.iloc[-1], df.iloc[-2]
    rows.append({
        "종목코드": 종목["종목코드"], "종목명": 종목["종목명"],
        "날짜": df.index[-1].strftime("%Y-%m-%d"),
        "종가": round(float(오늘["Close"])), "거래량": int(오늘["Volume"]),
        "5일이동평균": round(float(오늘["5일이동평균"])),
        "20일이동평균": round(float(오늘["20일이동평균"])),
        # 골든크로스: 어제는 5일선 ≤ 20일선, 오늘은 5일선 > 20일선
        "돌파": bool(어제["5일이동평균"] <= 어제["20일이동평균"] and 오늘["5일이동평균"] > 오늘["20일이동평균"]),
    })
    time.sleep(0.5)

표 = pd.DataFrame(rows)
print(표.drop(columns="돌파").to_string(index=False))
print("\n5일선이 20일선을 위로 돌파한 종목:")
print(표[표["돌파"]].drop(columns="돌파").to_string(index=False) if 표["돌파"].any() else "없음")
