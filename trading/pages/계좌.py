# Chapter 6 절 07 — Streamlit 대시보드
# 실행: streamlit run dashboard.py
# 프롬프트:
#  ① "Streamlit으로 자동매매 대시보드 만들어줘. 상단에 '자동매매 시스템'이라는 제목과 현재 시각 표시. 그 아래에 '매매 시작' 버튼과
#     '매매 중지' 버튼 나란히. '매매 시작'을 누르면 subprocess로 main.py를 백그라운드 실행하고 상태를 '실행 중'으로,
#     '매매 중지'를 누르면 그 프로세스를 종료하고 상태를 '정지'로 바꿔줘. 실행 중인 프로세스 ID는 세션 상태에 저장해서 중복 실행 방지도 넣어줘."
#  ② "잔고 섹션 추가해줘. t0424 응답에서 추정순자산, 평가금액, 평가손익을 숫자로 크게 표시해줘. 30초마다 자동으로 새로고침되게."
#  ③ "보유종목 섹션 추가해줘. 종목명, 잔고수량, 평균단가, 현재가, 수익률을 표로 보여줘. 수익률 플러스는 빨간색, 마이너스는 파란색으로."
#  ④ "오늘 매매 현황 섹션 추가해줘. trade_log.csv에서 오늘 날짜 기록만 읽어서 표로 보여줘. 하단에 오늘 총 수익금 합계도 표시해줘."
#  ⑤ "매매 대상 관리 섹션도 추가해줘. watchlist.csv를 표로 보여주고, 종목 추가·삭제와 매수상태(대기/보유) 변경을 화면에서 하면 CSV에 저장되게."
#  Ch9 절 04: "서버에서는 대시보드의 매매 시작·중지 버튼이 subprocess 대신 systemctl로 trading 서비스를 켜고 끄게 바꿔줘.
#             상태 표시도 systemctl is-active로." → .env에 RUN_MODE=server
#  Ch9 절 04: 비밀번호 — auth.py (DASHBOARD_PASSWORD)
#  디자인: "대시보드를 네이버페이 증권 스타일로 바꿔줘." → theme.py, .streamlit/config.toml
# 저장소의 엔진은 주문하지 않는다. 그래서 버튼 이름을 '매매 시작' 대신 '조건 지켜보기 시작'으로 했다.
# 왼쪽 메뉴 묶음은 dashboard.py의 st.navigation. 이 파일은 '장중'의 첫 화면(계좌)이다.
import os
import subprocess
import sys
from datetime import date, datetime
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

import theme
from auth import require_password
from disclaimer import 빈_관심종목, 엔진안내
from nav import 이음, 전략_안내
from strategy_pullback import load_watchlist, save_watchlist, 기준_이름
from webutil import 편집_끝, 편집할_관심종목

HERE = Path(__file__).resolve().parent.parent          # trading
SERVER = os.getenv("RUN_MODE", "local") == "server"     # 서버에서는 systemd가 main.py를 돌린다
require_password()
theme.apply()

# ───── 상단: 제목, 현재 시각
theme.머리말("자동매매 시스템", 오른쪽=f"{datetime.now():%Y.%m.%d %H:%M:%S} 기준")
이음("계좌")
전략_안내(펼침=load_watchlist().empty)          # 관심종목을 넣은 뒤에는 접어 둔다
st.divider()


def 서비스(명령: str) -> str:
    """systemctl로 trading 서비스 제어. start/stop은 sudo 권한 설정이 필요하다(ch09_server/README.md)."""
    cmd = ["systemctl", "is-active", "trading"] if 명령 == "status" else ["sudo", "-n", "systemctl", 명령, "trading"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return (r.stdout or r.stderr).strip()


def 지켜보기_제어():
    theme.소제목("조건 지켜보기")
    st.info(엔진안내)
    c1, c2 = st.container(), st.container()      # 오른쪽 카드가 좁아서 버튼을 위아래로 둔다
    if SERVER:
        실행중 = 서비스("status") == "active"
        if c1.button("조건 지켜보기 시작", type="primary", disabled=실행중, use_container_width=True):
            서비스("start")
            st.rerun()
        if c2.button("지켜보기 중지", disabled=not 실행중, use_container_width=True):
            서비스("stop")
            st.rerun()
        상태 = "실행 중 (systemd)" if 실행중 else "정지"
    else:
        proc = st.session_state.get("proc")
        실행중 = proc is not None and proc.poll() is None
        if c1.button("조건 지켜보기 시작", type="primary", disabled=실행중, use_container_width=True):
            logf = open(HERE / "main_stdout.log", "a", encoding="utf-8")
            st.session_state["proc"] = subprocess.Popen([sys.executable, "main.py"], cwd=HERE, stdout=logf, stderr=logf)
            st.session_state["pid"] = st.session_state["proc"].pid
            st.rerun()
        if c2.button("지켜보기 중지", disabled=not 실행중, use_container_width=True):
            proc.terminate()
            st.session_state["proc"] = None
            st.rerun()
        상태 = f"실행 중 · PID {st.session_state.get('pid')}" if 실행중 else "정지"
    st.html(f'<div style="margin-top:4px">상태 <span class="nv-pill {"green" if 실행중 else "gray"}">'
            f'{"●" if 실행중 else "○"} {escape(상태)}</span></div>')
    if not SERVER:
        st.caption("브라우저를 새로고침하면 버튼이 프로세스를 잊는다. 서버에서는 RUN_MODE=server로 systemd를 쓴다(Chapter 9 절 04).")


# ───── 잔고 + 보유종목 (30초마다 이 부분만 새로고침)
@st.fragment(run_every="30s")
def 잔고와_보유종목():
    from get_holdings import get_holdings
    h = get_holdings()
    theme.소제목("내 계좌", f"갱신 {datetime.now():%H:%M:%S} · 30초마다")
    if not h:
        st.warning("잔고 조회 실패 — 토큰과 .env를 확인하자.")
        return
    원금 = h["평가금액"] - h["평가손익"]
    손익률 = h["평가손익"] / 원금 * 100 if 원금 > 0 else 0
    theme.타일([
        ("추정순자산", f"{h['추정순자산']:,.0f}원", ""),
        ("평가금액", f"{h['평가금액']:,.0f}원", ""),
        ("평가손익", f"{h['평가손익']:+,.0f}원", theme.등락(손익률, f"{abs(손익률):.2f}%")),
        ("실현손익", f"{h['실현손익']:+,.0f}원", ""),
        ("추정 D+2 예수금", f"{h['추정D2예수금']:,.0f}원", ""),
    ])

    theme.소제목("보유종목", f"{len(h['보유종목'])}종목")
    if not h["보유종목"]:
        st.html('<div class="nv-empty">보유한 주식이 없어요</div>')
        return
    행들 = []
    for x in h["보유종목"]:
        r = x["수익률"]
        행들.append([
            f'<span class="name">{escape(x["종목명"])}</span><span class="code">{escape(x["종목코드"])}</span>',
            f"{x['잔고수량']:,}",
            f"{x['평균단가']:,.0f}",
            f'<span style="color:{theme.색(r)};font-weight:700">{x["현재가"]:,.0f}</span>',
            f'<span style="color:{theme.색(r)}">{x["평가손익"]:+,.0f}</span>',
            theme.등락(r, f"{abs(r):.2f}%"),
        ])
    theme.표(["종목명", "잔고수량", "평균단가", "현재가", "평가손익", "수익률"], 행들, 높이=560)


# ───── 오늘 매매 현황
def 오늘_매매():
    theme.소제목("오늘 매매", date.today().strftime("%m.%d"))
    log_path = HERE / "trade_log.csv"
    if not log_path.exists():
        st.html('<div class="nv-empty">trade_log.csv가 아직 없다.</div>')
        return
    tl = pd.read_csv(log_path, dtype={"종목코드": str})
    오늘 = tl[tl["날짜"].astype(str) == date.today().isoformat()]
    if 오늘.empty:
        st.html('<div class="nv-empty">오늘 매매 기록이 없다.</div>')
        return
    줄 = "".join(
        f'<div class="row"><div><div class="nm">{escape(str(r.종목명))}</div>'
        f'<div class="sub">{r.수량:,}주 · {r.매수가:,.0f} → {r.매도가:,.0f} · {escape(str(r.매수조건))}</div></div>'
        f'<div class="rt"><div style="color:{theme.색(r.수익금)}">{r.수익금:+,.0f}원</div>'
        f'<div class="sub">{theme.등락(r.수익률, f"{abs(r.수익률):.2f}%")}</div></div></div>'
        for r in 오늘.itertuples())
    st.html(f'<div class="nv-list">{줄}</div>')
    합계 = 오늘["수익금"].sum()
    st.html(f'<div class="nv-list"><div class="row" style="border-top:1px solid {theme.LINE}">'
            f'<div class="nm">오늘 총 수익금</div><div class="rt" style="color:{theme.색(합계)}">{합계:+,.0f}원</div></div></div>')


왼쪽, 오른쪽 = st.columns([7, 3], gap="large")
with 왼쪽:
    잔고와_보유종목()
with 오른쪽:
    with st.container(border=True):
        지켜보기_제어()
    with st.container(border=True):
        오늘_매매()

st.divider()

# ───── 매매 대상 관리 — 여기서는 상태만 고친다. 종목과 숫자는 관심종목 화면에서.
theme.소제목("매매 대상 관리", "매수·매도상태만 고친다. 엔진은 이 칸을 바꾸지 않는다. 종목과 숫자는 관심종목에서")
st.page_link("pages/관심종목.py", label="관심종목으로 이동")
if 저장됨 := st.session_state.pop("상태_저장됨", None):
    st.success(저장됨)
wl, 편집키 = 편집할_관심종목("상태")
if wl.empty:
    st.info(f"{빈_관심종목} 관심종목 화면에서 추가한다.")
else:
    상태표 = wl[["종목명", "종목코드", "매수상태", "매도상태"]].copy()
    상태표.insert(2, "매수기준", [기준_이름(r) for _, r in wl.iterrows()])
    편집 = st.data_editor(
        상태표, key=편집키, num_rows="fixed", use_container_width=True, hide_index=True,
        disabled=["종목명", "종목코드", "매수기준"],
        column_config={
            "매수상태": st.column_config.SelectboxColumn(options=["대기", "보유"], required=True),
            "매도상태": st.column_config.SelectboxColumn(options=["대기", "매도"], required=True),
        })
    if st.button("상태 저장", type="primary"):
        지금 = load_watchlist()                           # 그사이 관심종목 화면에서 바꿨을 수 있으니 다시 읽고, 고친 칸만 바꾼다
        바뀜 = 0
        for 칸 in ("매수상태", "매도상태"):
            for i in 편집.index[편집[칸] != 상태표[칸]]:
                지금.loc[지금["종목코드"] == 편집.loc[i, "종목코드"], 칸] = 편집.loc[i, 칸]
                바뀜 += 1
        if not 바뀜:
            st.info("바뀐 상태가 없다.")
        else:
            try:
                save_watchlist(지금)
            except PermissionError:
                st.error("watchlist.csv가 Excel 같은 다른 프로그램에 열려 있어 저장하지 못했다. 그 창을 닫고 다시 저장하자.")
            else:
                st.session_state["상태_저장됨"] = f"상태 {바뀜}곳을 저장했다. 실행 중인 엔진은 다음 바퀴부터 반영한다."
                편집_끝("상태")
                st.rerun()
