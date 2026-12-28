# Chapter 6 절 07 — Streamlit 대시보드 입구
# 실행: streamlit run dashboard.py
# 화면 묶음과 순서는 nav.py. 계좌 본문은 pages/계좌.py.
import streamlit as st

from disclaimer import 사이드바
from nav import 메뉴

st.set_page_config(page_title="자동매매 시스템", page_icon="📈", layout="wide")
쪽 = st.navigation(메뉴())
사이드바()          # 모든 화면이 이 입구를 거치므로 여기 한 곳에서만 띄운다
쪽.run()
