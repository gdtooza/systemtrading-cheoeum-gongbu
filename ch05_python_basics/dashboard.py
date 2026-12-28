# Chapter 5 — 첫 Streamlit 대시보드
# 실행: streamlit run dashboard.py
# 프롬프트: "streamlit 설치하고 dashboard.py를 만들어줘. 제목은 '나만의 HTS'. hello.py처럼 yfinance로 삼성전자 최근 5일 종가를
#           받아서 표와 선 그래프로 보여줘. 다 만들면 streamlit run dashboard.py로 실행해줘."
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="나만의 HTS", page_icon="📈")
st.title("나만의 HTS")

df = yf.download("005930.KS", period="5d", progress=False, auto_adjust=False)
if df.empty:
    st.error("데이터를 받지 못했다. 인터넷 연결을 확인하자.")
    st.stop()

종가 = df["Close"]["005930.KS"].rename("종가")
종가.index = 종가.index.date

st.subheader("삼성전자 최근 5일 종가")
st.dataframe(종가.to_frame().style.format("{:,.0f}원"))
st.line_chart(종가)
