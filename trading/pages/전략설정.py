# Chapter 6 절 06 · Chapter 8 절 02 — 전략 설정을 화면에서
# 프롬프트: "pages/전략설정.py를 만들어줘. watchlist.csv의 종목별 단기이평·장기이평·목표수익률·손절률·투입금액을 표에서 고치고 저장하게.
#           그 아래에 config.py의 계좌 안전장치(동시 보유 종목 수, 일일 손실 한도)를 숫자 입력칸으로 보여주고 저장하게.
#           저장할 때 '정말 바꿀까요?' 확인을 한 번 더 받아줘."
# 종목별 숫자는 관심종목 화면 한 곳에서만 고친다. 여기서는 확인만 하고, 계좌 안전장치(config.py)를 고친다.
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent))  # trading 폴더
import importlib
import re

import pandas as pd

import theme
from disclaimer import 빈_관심종목
from strategy_pullback import load_watchlist, 기준_이름
from webutil import HERE, setup

CONFIG = HERE / "config.py"
안전장치 = {"MAX_HOLDINGS": "동시 보유 종목 수", "DAILY_LOSS_LIMIT_PCT": "일일 손실 한도(%)"}

st = setup("전략 설정", "종목별 숫자를 확인하고 계좌 안전장치를 정한다. 고친 뒤 '정말 바꿀까요?'에서 한 번 더 확인한다.")
if msg := st.session_state.pop("설정_저장됨", None):
    st.success(msg)


def 숫자(v):
    """CSV·config.py에 4.0 대신 4로 쓴다."""
    if v is None or pd.isna(v):
        return None
    v = float(v)
    return int(v) if v.is_integer() else v


def 보기(v) -> str:
    return "꺼짐" if v is None else f"{v:,}"


def config_저장(새값: dict):
    """config.py에서 해당 줄의 값만 바꾼다. 주석과 줄 맞춤은 그대로 둔다."""
    src = CONFIG.read_text(encoding="utf-8")
    def 바꾸기(m, v):
        새 = repr(v)
        if not m.group(3):
            return m.group(1) + 새
        return m.group(1) + 새.ljust(len(m.group(2) + m.group(3)) - 1) + " "

    for 이름, v in 새값.items():
        패턴 = re.compile(rf"^({이름}\s*=\s*)(\S+)([ \t]*)", re.M)
        if not 패턴.search(src):
            raise ValueError(f"config.py에서 {이름} 줄을 못 찾았다.")
        src = 패턴.sub(lambda m: 바꾸기(m, v), src, count=1)
    CONFIG.write_text(src, encoding="utf-8")


@st.dialog("정말 바꿀까요?")
def 확인(종류: str, 변경: list[str], 저장):
    st.write(f"**{종류}**에서 아래 {len(변경)}곳이 바뀐다.")
    st.code("\n".join(변경), language=None)
    st.caption("실행 중인 main.py는 시작할 때 읽은 값으로 돈다. 조건 지켜보기를 껐다 켜야 반영된다.")
    c1, c2 = st.columns(2)
    if c1.button("예, 저장", type="primary", use_container_width=True):
        try:
            저장()
        except PermissionError:
            st.error("파일이 다른 프로그램(Excel 등)에 열려 있어 저장하지 못했다. 그 창을 닫고 다시 저장하자.")
            return
        except ValueError as e:
            st.error(str(e))
            return
        st.session_state["설정_저장됨"] = f"{종류} 저장 완료 — {len(변경)}곳 바뀜"
        st.rerun()
    if c2.button("취소", use_container_width=True):
        st.rerun()


# ───── 종목별 숫자 (watchlist.csv) — 보기만 한다
theme.소제목("종목별 숫자", "watchlist.csv · 고치는 곳은 관심종목 화면")
wl = load_watchlist()
if wl.empty:
    st.info(f"{빈_관심종목} 관심종목 화면에서 먼저 추가하자.")
else:
    표 = wl[["종목명", "종목코드", "목표수익률", "손절률", "투입금액"]].copy()
    표.insert(2, "매수기준", [기준_이름(r) for _, r in wl.iterrows()])
    st.dataframe(표, hide_index=True, use_container_width=True, column_config={
        "목표수익률": st.column_config.NumberColumn("목표수익률(%)", format="%g"),
        "손절률": st.column_config.NumberColumn("손절률(%)", format="%g"),
        "투입금액": st.column_config.NumberColumn("투입금액(원)", format="%d")})
st.page_link("pages/관심종목.py", label="관심종목에서 고치기")

st.divider()

# ───── 계좌 안전장치 (config.py)
theme.소제목("계좌 안전장치", "config.py · 비우면 그 장치는 꺼진다")
st.caption("저장소의 엔진은 주문하지 않는다. 여기 숫자에 닿으면 매수 조건을 로그에 적지 않는다.")
import config  # noqa: E402
config = importlib.reload(config)
c1, c2 = st.columns(2)
새_보유 = c1.number_input("동시 보유 종목 수", min_value=1, max_value=100, step=1, value=config.MAX_HOLDINGS,
                       placeholder="비우면 꺼짐", help="이 수만큼 들고 있으면 매수 조건을 적지 않는다. 예: 10")
새_손실 = c2.number_input("일일 손실 한도(%)", min_value=-50.0, max_value=-0.1, step=0.5, format="%.1f",
                       value=None if config.DAILY_LOSS_LIMIT_PCT is None else float(config.DAILY_LOSS_LIMIT_PCT),
                       placeholder="비우면 꺼짐",
                       help=f"그날 실현손익이 시드({config.SEED:,}원)의 이 % 이하면 그날은 매수 조건을 적지 않는다. 갖고 있는 종목의 손절과 익절 조건은 계속 본다. 음수로 넣는다. 예: -2")
if 새_손실 is not None:
    st.caption(f"일일 손실 한도 {새_손실:.1f}% = 하루 {config.SEED * 새_손실 / 100:,.0f}원 손실이면 매수 조건 멈춤 (시드 {config.SEED:,}원 기준)")
if st.button("안전장치 저장", type="primary"):
    새값 = {"MAX_HOLDINGS": 숫자(새_보유), "DAILY_LOSS_LIMIT_PCT": 숫자(새_손실)}
    변경 = [f"{안전장치[k]} ({k}): {보기(getattr(config, k))} → {보기(v)}"
          for k, v in 새값.items() if getattr(config, k) != v]
    if not 변경:
        st.info("바뀐 숫자가 없다.")
    else:
        확인("계좌 안전장치", 변경, lambda: config_저장(새값))
