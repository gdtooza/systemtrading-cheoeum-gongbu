# Chapter 9 절 04 — 대시보드 비밀번호
# 프롬프트: "Streamlit 대시보드 첫 화면에 비밀번호 입력창을 붙여줘. 비밀번호는 .env의 DASHBOARD_PASSWORD에서 읽고,
#           맞아야 나머지 화면이 보이게 해줘."
# 모든 화면(dashboard.py, pages/의 파일) 맨 위에서 require_password()를 부른다.
import hmac
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env")
load_dotenv(HERE.parent / ".env")


def require_password():
    비번 = os.getenv("DASHBOARD_PASSWORD", "")
    if not 비번:                      # 비밀번호를 안 정했으면 내 PC에서만 쓰는 것으로 보고 통과
        return
    if st.session_state.get("인증됨"):
        return
    입력 = st.text_input("비밀번호", type="password")
    if 입력 and hmac.compare_digest(입력, 비번):
        st.session_state["인증됨"] = True
        st.rerun()
    elif 입력:
        st.error("비밀번호가 틀렸다.")
    st.stop()                         # 인증 전에는 아래 화면을 그리지 않는다
