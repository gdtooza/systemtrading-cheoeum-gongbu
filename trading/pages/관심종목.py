# 관심종목 — watchlist.csv 편집 + trade_log.csv 보기
# 프롬프트: "대시보드에 '관심종목' 화면을 추가해줘. watchlist.csv를 표로 보여주고, 표에서 바로 고친 뒤
#           '저장'을 누르면 CSV에 저장되게. 종목코드는 문자로 읽어서 앞의 0이 날아가지 않게.
#           아래에는 trade_log.csv도 표로."
#           "종목명을 입력하면 종목코드가 자동으로 입력되게 해줘."
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent))  # trading 폴더
import pandas as pd

from disclaimer import 빈_관심종목, 빈_매매기록
from strategy_pullback import load_watchlist, save_watchlist, 빈칸_안내
from webutil import (HERE, setup, watchlist_검사, 관심종목_편집칸, 그사이_바뀐_것_지키기, 명단_미리받기, 초안_두기, 코드_없는_줄, 코드_채우기,
                     편집_끝, 편집할_관심종목)

st = setup("관심종목", "지켜볼 종목과 숫자를 여기서 정한다. 숫자는 당신이 직접 넣는다. 표에서 바로 고치고 '저장'을 누른다.")
LOG = HERE / "trade_log.csv"
명단일 = 명단_미리받기()

# ───── 관심종목 (watchlist.csv) — 고칠 수 있는 표
st.subheader("관심종목 · watchlist.csv")

if 저장됨 := st.session_state.pop("관심종목_저장됨", None):
    st.success(저장됨)
원본, 편집키 = 편집할_관심종목("관심종목")
if 할일 := 빈칸_안내(원본):
    st.warning("빈 칸이 있는 종목은 계산하지 않는다.\n\n" + "\n".join(f"- {m}" for m in 할일))
if 원본.empty:
    st.info(f"{빈_관심종목} 표 맨 아래 빈 줄에 종목명을 쓰면 종목코드가 채워진다. 숫자 칸은 직접 채운다. 예시 숫자는 watchlist_example.csv에 있다.")
st.caption("**매수기준**이 '이평선'이고 기간이 20이면 20일선까지 내려왔을 때 매수 조건에 닿은 것으로 본다. "
           "'엔벨롭 하단'이고 기간 20, 폭 20이면 20일선보다 20% 아래까지 내려왔을 때다.")

편집 = st.data_editor(
    st.session_state.get("관심종목_초안", 원본),   # 종목코드를 채운 표가 있으면 그것을 이어서 고친다
    num_rows="dynamic",          # 맨 아래 빈 줄에 쓰면 추가, 행을 골라 휴지통을 누르면 삭제
    hide_index=True,
    width="stretch",
    key=편집키,
    placeholder="",
    column_order=["종목명", "종목코드", *[c for c in 원본.columns if c not in ("종목명", "종목코드")]],
    column_config=관심종목_편집칸(),
)

# ───── 종목명만 쓴 줄은 종목코드를 찾아 채운다
if 코드_없는_줄(편집).any():
    try:
        with st.spinner("종목 명단을 받는 중…"):
            명단 = 명단일.result(timeout=60)
    except Exception:
        st.warning("종목 명단을 받지 못해 종목코드를 채우지 못했다. 인터넷 연결을 확인하거나 종목코드를 직접 쓴다.")
    else:
        채운표, 채움, 못찾음 = 코드_채우기(편집, 명단)
        if 채움:
            초안_두기("관심종목", 채운표)
            st.rerun()
        st.warning("종목코드를 채우지 못한 줄이 있다. 이름을 고치거나 종목코드를 직접 쓴다.\n\n" + "\n".join(f"- {m}" for m in 못찾음))
if "관심종목_초안" in st.session_state:
    st.info("종목코드를 채웠다. 아직 저장하지 않았다. 맞는지 보고 '저장'을 누른다.")
    if st.button("저장하지 않고 되돌리기"):
        편집_끝("관심종목")
        st.rerun()

if st.button("저장", type="primary"):
    # 5930처럼 0을 빼고 쳐도 005930으로 맞춘다. 종목코드가 비거나 겹치거나, 숫자가 0 이하이면 저장하지 않는다.
    저장할, 문제 = watchlist_검사(편집)
    if 문제:
        st.error("저장하지 않았다. 고친 뒤 다시 저장하자.\n\n" + "\n".join(f"- {m}" for m in 문제))
    else:
        try:
            저장할 = 그사이_바뀐_것_지키기(원본, 저장할, load_watchlist())
            save_watchlist(저장할)
            st.session_state["관심종목_저장됨"] = (f"watchlist.csv에 {len(저장할)}종목을 저장했다. "
                                           "실행 중인 엔진은 다음 바퀴부터 반영한다.")
            편집_끝("관심종목")
            st.rerun()
        except PermissionError:
            st.error("watchlist.csv가 Excel 같은 다른 프로그램에 열려 있어 저장하지 못했다. 그 창을 닫고 다시 저장하자.")

st.divider()

# ───── 매매 기록 (trade_log.csv) — 보기만 하는 표
st.subheader("매매 기록 · trade_log.csv")

기록 = pd.read_csv(LOG, dtype={"종목코드": str}) if LOG.exists() else pd.DataFrame()
if 기록.empty:
    st.info(f"{빈_매매기록} 예시는 trade_log_example.csv에 있다.")
else:
    기록 = 기록.sort_values("날짜", ascending=False)
    st.dataframe(
        기록,
        hide_index=True,
        width="stretch",
        column_config={
            "매수가": st.column_config.NumberColumn(format="%d"),
            "매도가": st.column_config.NumberColumn(format="%d"),
            "수익금": st.column_config.NumberColumn(format="%d"),
            "수익률": st.column_config.NumberColumn("수익률(%)", format="%.1f"),
        },
    )
    st.caption(f"모두 {len(기록)}건 · 총 수익금 {기록['수익금'].sum():+,.0f}원")
