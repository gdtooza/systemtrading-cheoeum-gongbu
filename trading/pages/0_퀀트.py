# 퀀트 — 마법공식 순위
# 왼쪽 메뉴에 '퀀트'로 뜬다. 명단은 ch07_strategies/magic_ranking.csv.
from datetime import datetime
from html import escape

import pandas as pd

import theme
from disclaimer import 순위안내
from webutil import CH08, setup

st = setup(
    "퀀트",
    "S&P500에서 금융·유틸리티를 뺀 뒤, 이익수익률과 자본수익률 순위를 더한 순서. 조엘 그린블랫 마법공식.",
)

import magic_screen_sp500 as 마법

경로 = CH08 / "magic_ranking.csv"
c1, c2, c3 = st.columns([1.2, 1.2, 3], vertical_alignment="bottom")
개수 = c1.number_input("뽑을 종목 수", min_value=1, max_value=400, value=None, step=1, placeholder="직접 넣는다")
배당만 = c2.checkbox("배당 있는 종목만", value=False)
재탐색 = c3.button("조건대로 계산", type="primary", disabled=개수 is None)
진행칸 = st.empty()
st.caption("뽑을 종목 수를 넣으면 버튼이 살아난다. S&P500 재무를 다시 받아 계산한다. 10분 안팎 걸리고, 그 사이 이 화면을 새로고침하면 중단된다. 명단 파일은 계산이 끝난 뒤에만 바뀐다.")

st.info(순위안내)
if not 경로.exists():
    st.info("아직 결과가 없다. 뽑을 종목 수를 넣고 '조건대로 계산'을 누르면 만들어 저장한다.")
else:
    df = pd.read_csv(경로)
    이익열 = "이익수익률" if "이익수익률" in df.columns else "EarningYield"
    자본열 = "자본수익률" if "자본수익률" in df.columns else "ROIC"
    점수열 = "순위합" if "순위합" in df.columns else "최종순위점수"
    시각 = datetime.fromtimestamp(경로.stat().st_mtime)
    일위 = df.iloc[0]
    theme.타일([
        ("종목 수", str(len(df)), "마지막 계산 결과"),
        ("1위", str(일위["티커"]), escape(str(일위["종목명"]))),
        ("명단 시각", f"{시각:%m.%d %H:%M}", "magic_ranking.csv"),
    ])

    theme.소제목("마법공식 상위", "이익수익률 = EBIT ÷ 기업가치 · 자본수익률 = EBIT ÷ 투하자본 · 순위합이 작을수록 상위")
    행 = []
    for i, r in enumerate(df.itertuples(), 1):
        행.append([
            str(i),
            f'<span class="name">{escape(str(r.종목명))}</span><span class="code">{escape(str(r.티커))}</span>',
            escape(str(r.섹터)),
            f"{getattr(r, 이익열) * 100:.1f}%",
            f"{getattr(r, 자본열) * 100:.1f}%",
            f"{getattr(r, 점수열):.0f}",
        ])
    theme.표(["순위", "종목", "섹터", "이익수익률", "자본수익률", "순위합"], 행)
    st.caption("출처: 조엘 그린블랫(Joel Greenblatt)의 마법공식, 『The Little Book That Beats the Market』(2005). 야후 파이낸스 데이터로 단순화한 학습용 구현이며 원저자와 무관하다.")
    st.caption("연 1회 교체 계획표는 리밸런싱 화면의 '마법공식 (미국 주식)' 탭에서 본다. 주문하지 않는다.")
    st.page_link("pages/7_리밸런싱.py", label="리밸런싱으로 이동")

if 재탐색:
    def 진행(완료, 전체, 성공, 티커):
        진행칸.progress(완료 / 전체, text=f"{완료}/{전체} · {티커} · 계산 {성공}")

    진행칸.progress(0, text="S&P500 명단을 받는 중")
    try:
        마법.순위매기기(경로, int(개수), 배당만=배당만, 진행=진행)
    except Exception as e:
        st.error(f"계산 실패: {e}")
    else:
        st.rerun()
