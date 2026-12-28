# Chapter 5 절 02
# 프롬프트: "watchlist.csv를 pandas로 읽어서 출력하는 코드 짜줘."
import pandas as pd

# 종목코드는 문자열로 읽는다. 숫자로 읽으면 005930이 5930이 된다.
df = pd.read_csv("watchlist.csv", dtype={"종목코드": str})
print(df)
