# Chapter 7 사례 ① — 스크리닝 결과를 웹 화면으로
# 프롬프트:
#  "Streamlit 대시보드에 '스크리닝' 페이지를 추가해줘. '오늘 스크리닝 실행' 버튼을 누르면 앞에서 만든 거래대금 상위 스크리너를 돌려서
#   결과를 표로 보여줘. 표의 각 행에 체크박스를 달고, 체크한 종목을 '관심종목에 추가' 버튼으로 watchlist.csv에 넣게 해줘.
#   매수조건은 7일선·15일선·엔벨롭하단 중에서 고르게."
#   → 저장소 화면은 종목코드와 종목명만 넣는다. 매수기준과 숫자는 관심종목 화면에서 직접 채운다.
#  "마법공식 순위(magic_ranking.csv)와 성장주 스크리너 결과(growth_screener.csv)도 같은 페이지에 탭으로 보여줘."
# pages 폴더에 넣으면 대시보드 왼쪽 메뉴에 '스크리닝'이 생긴다. (streamlit run dashboard.py 로 실행)
import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

HERE = Path(__file__).resolve().parent.parent           # trading 폴더
sys.path.insert(0, str(HERE))
import theme  # noqa: E402
from auth import require_password  # noqa: E402

try:
    st.set_page_config(page_title="스크리닝", page_icon="📈", layout="wide")
except st.errors.StreamlitAPIException:
    pass
require_password()
theme.apply()
st.title("스크리닝")
st.caption("조건은 당신이 정한다. 스크리너가 1차로 거른 결과를 사람이 다시 본다. 악재·하루짜리 테마는 사람이 뺀다(Chapter 2).")
from disclaimer import 순위안내
st.info(순위안내)
from nav import 이음
from webutil import CH08, 관심종목에_추가
이음("스크리닝")

탭1, 탭2, 탭3 = st.tabs(["거래대금 상위", "마법공식", "성장주"])

with 탭1:
    c1, c2, c3 = st.columns([1, 1, 2], vertical_alignment="bottom")
    시장 = c1.selectbox("시장", ["전체", "코스피", "코스닥"])
    개수 = c2.number_input("뽑을 종목 수", min_value=1, max_value=200, value=None, step=10, placeholder="직접 넣는다")
    if c3.button("오늘 스크리닝 실행", type="primary", disabled=개수 is None):
        from screener import run
        with st.spinner(f"거래대금 상위 {개수}종목을 받는 중…"):
            st.session_state["결과"] = run(시장, int(개수))
    결과 = st.session_state.get("결과")
    if 결과 is None and (HERE / "screen_result.csv").exists():
        결과 = pd.read_csv(HERE / "screen_result.csv", dtype={"종목코드": str})
        st.caption("가장 최근 저장된 결과(screen_result.csv)를 보여준다.")
    if 결과 is None or len(결과) == 0:
        st.info("아직 결과가 없다. 뽑을 종목 수를 넣고 장중이나 장 마감 후에 실행하자.")
    else:
        표 = 결과.sort_values("거래대금순위").assign(선택=False)[["선택", "거래대금순위", "종목코드", "종목명", "현재가", "등락률"]]
        편집 = st.data_editor(표, hide_index=True, use_container_width=True, disabled=[c for c in 표.columns if c != "선택"],
                            column_config={"선택": st.column_config.CheckboxColumn(),
                                           "등락률": st.column_config.NumberColumn(format="%.2f%%")})
        고른 = 편집[편집["선택"]]
        if st.button(f"관심종목에 추가 ({len(고른)}개)", disabled=고른.empty):
            넣음 = 관심종목에_추가(고른)
            st.success(f"{넣음}종목 추가 (이미 있던 {len(고른) - 넣음}종목은 건너뜀). 숫자 칸은 비어 있다. 관심종목 화면에서 직접 채운다.")
            st.page_link("pages/관심종목.py", label="관심종목으로 이동")


with 탭2:
    파일 = next((p for p in (CH08 / "magic_ranking.csv", HERE / "magic_ranking.csv") if p.exists()), None)
    if not 파일:
        st.info("아직 결과가 없다. 퀀트 화면에서 뽑을 종목 수를 넣고 직접 계산하면 여기에도 보인다.")
        st.page_link("pages/0_퀀트.py", label="퀀트로 이동")
    else:
        df = pd.read_csv(파일)
        열 = ["티커", "종목명", "섹터", "이익수익률", "자본수익률", "ROIC", "EarningYield", "순위합", "최종순위점수"]
        st.caption(f"{파일.name} — 수정 시각 {pd.Timestamp.fromtimestamp(파일.stat().st_mtime):%Y-%m-%d %H:%M}")
        st.dataframe(df[[c for c in 열 if c in df.columns]], hide_index=True, use_container_width=True)
        st.caption("퀀트 화면에서 마지막으로 계산한 결과다. 리밸런싱 화면에서 지금 보유와 비교한 계획표를 볼 수 있다.")
        st.page_link("pages/0_퀀트.py", label="퀀트로 이동")
        st.page_link("pages/7_리밸런싱.py", label="리밸런싱으로 이동")

with 탭3:
    # 프롬프트: "스크리닝 페이지에 '성장주' 탭을 추가해줘. growth_screener.csv를 표로 보여주고, 종목을 누르면
    #           3개년 매출·영업이익·ROE를 막대그래프로 그려줘. 체크한 종목은 '관심종목에 추가' 버튼으로 watchlist.csv에 넣게."
    #   → 저장소 화면에는 '관심종목에 추가' 버튼을 두지 않는다. 옮길 종목은 관심종목 화면에서 직접 넣는다.
    st.caption("3년 동안 매출과 영업이익이 해마다 늘고, ROE가 떨어지지 않고, 3년 모두 흑자인 종목을 거른다. .env의 DART_API_KEY가 필요하다.")
    c1, c2, c3 = st.columns([1, 1, 2], vertical_alignment="bottom")
    범위 = {"시가총액 상위 200종목": 200, "시가총액 상위 500종목": 500, "시가총액 상위 1,000종목": 1000, "코스피·코스닥 전체": None}
    볼범위 = c1.selectbox("찾을 범위", list(범위),
                       help="이 범위의 종목을 하나씩 조회해 조건에 맞는 것만 남긴다. 넓을수록 오래 걸린다. 처음에는 200종목으로 해 본다.")
    최소ROE = c2.number_input("올해 ROE 최소(%)", min_value=0.0, value=None, step=1.0, placeholder="직접 넣는다")
    if c3.button("조건대로 찾기", type="primary", disabled=최소ROE is None):
        막대 = st.progress(0.0, text="KRX 명단을 받는 중")
        try:
            from growth_screener import 찾기                    # 불러오면서 .env도 읽는다
            if not os.getenv("DART_API_KEY"):
                st.error("찾기를 시작하지 않았다. .env에 DART_API_KEY가 없다. OpenDART(https://opendart.fss.or.kr)에서 "
                         "인증키를 받아 .env에 넣고, 대시보드를 껐다 켠다.")
            else:
                찾기(CH08 / "growth_screener.csv", 범위[볼범위], 최소ROE,
                   진행=lambda i, 전체, 통과: 막대.progress(i / 전체, text=f"{i}/{전체} · 통과 {통과}종목"))
        except Exception as e:
            st.error(f"찾지 못했다. 인터넷 연결을 확인하고 잠시 뒤 다시 해보자. ({e})")
        막대.empty()
    g파일 = next((p for p in (CH08 / "growth_screener.csv", HERE / "growth_screener.csv") if p.exists()), None)
    gdf = pd.read_csv(g파일, dtype={"종목코드": str}) if g파일 else None
    if gdf is None:
        st.info("아직 결과가 없다. 위 조건을 넣고 직접 찾는다.")
    elif gdf.empty:
        st.info("조건을 통과한 종목이 없다. 찾을 범위나 ROE를 바꿔 보자.")
    else:
        st.caption(f"{g파일.name} — 통과 {len(gdf)}종목 · 수정 시각 {pd.Timestamp.fromtimestamp(g파일.stat().st_mtime):%Y-%m-%d %H:%M}")
        보여줄 = [c for c in ["종목코드", "종목명", "시장", "기준연도", "매출액(당기)", "영업이익(당기)", "ROE(당기,%)"] if c in gdf.columns]
        st.dataframe(gdf[보여줄], hide_index=True, use_container_width=True)
        고름 = st.selectbox("그래프 볼 종목", gdf["종목명"].tolist())
        if 고름:
            row = gdf[gdf["종목명"] == 고름].iloc[0]
            try:
                from dart_financials import get_3years
                import plotly.graph_objects as go
                d = get_3years(str(row["종목코드"]).zfill(6))
            except Exception as e:
                d, go = None, None
                st.warning(f"재무를 못 불러왔다: {e}")
            if d:
                연 = d["기준연도"]
                xs = [str(연 - 2), str(연 - 1), str(연)]
                매출, 영업, 순익, 자본 = d["매출액"], d["영업이익"], d["당기순이익"], d["자본총계"]
                roe = [n / e * 100 for n, e in zip(순익, 자본)]
                c1, c2, c3 = st.columns(3)
                for col, title, ys, unit in (
                    (c1, "매출액", [v / 1e8 for v in 매출], "억 원"),
                    (c2, "영업이익", [v / 1e8 for v in 영업], "억 원"),
                    (c3, "ROE", roe, "%"),
                ):
                    fig = go.Figure(go.Bar(x=xs, y=ys, marker_color="#03C75A"))
                    fig.update_layout(title=f"{title} ({unit})", height=260, margin=dict(l=10, r=10, t=40, b=10),
                                      yaxis_title=unit)
                    col.plotly_chart(fig, use_container_width=True)
