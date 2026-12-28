# Chapter 2 절 06 — 델타 관찰 (엑셀 「델타 관찰 시트」의 웹 버전)
# 기준선 부근에 온 날을 한 줄씩 적고, 델타를 바꿔 가며 체결·승률·손익비·기대값을 본다.
# 기록은 trading/observations.csv에 저장된다. CSV로 내보내고 불러올 수도 있다.
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent))  # trading 폴더
import pandas as pd

from webutil import HERE, setup
from observe_calc import BASES, COLS, DELTAS, compare, rows_detail, stats

st = setup("델타 관찰", "7일선 매매라면 그날의 7일선 가격과 그날 저가를 넣는다. 델타에 따라 같은 날도 사지기도, 안 사지기도 한다.")
FILE = HERE / "observations.csv"


def load() -> pd.DataFrame:
    if FILE.exists():
        df = pd.read_csv(FILE)
    else:
        df = pd.DataFrame([{"종목명": "삼성전자", "날짜": "2026-06-15", "기준선 종류": "7일선", "기준선 값": 70000,
                            "당일 저가": 69300, "이후 최고가": 72500, "이후 최저가": 68800, "이후 최저 종가": 69500, "N일 후 종가": 71500,
                            "메모": "예시 행 — 지우고 시작"}])
    for c in COLS:
        if c not in df.columns:
            df[c] = None
    return df[COLS]


# ① 설정
with st.container(border=True):
    c1, c2, c3, c4, c5 = st.columns([3, 1.2, 1.2, 1.6, 1.6])
    delta = c1.select_slider("델타 (매수가 = 기준선 × (1+델타))", options=DELTAS, value=-0.005, format_func=lambda d: f"{d:+.1%}")
    tp = c2.number_input("익절 %", value=3.0, step=0.5) / 100
    sl_raw = c3.number_input("손절 % (0이면 없음)", value=5.0, step=0.5)
    sl = sl_raw / 100 if sl_raw > 0 else None
    basis = c4.radio("손절 기준", BASES, horizontal=True,
                     help="장중: 저가가 손절가를 건드리면 손절가에 판다. 종가: 종가가 손절가 아래로 마감해야 그 종가에 판다.")
    both = c5.radio("익절·손절 둘 다 닿으면", ["손절", "익절"], horizontal=True, help="순서를 모르면 손절(보수적)")
    if basis == "종가":
        st.caption("종가 손절: 장중에 손절가를 깨도 종가가 회복하면 버틴다. 대신 종가에 팔아 손실이 손절 %보다 커질 수 있다. "
                   "'이후 최저 종가'(매수일 종가 포함, 보유 기간 안 가장 낮은 종가)를 채워야 한다. 비면 N일 후 종가로 판단한다.")

# ④ 기록 (먼저 편집 → 위 결과가 바로 바뀐다)
st.subheader("관찰 기록")
st.caption("기준선 부근에 온 날마다 한 줄. 반등이 안 나온 날도 반드시 적는다. 이후 최고·최저가, 이후 최저 종가, N일 후 종가는 보유할 기간(예: 5거래일) 안에서 본다.")
data = st.data_editor(load(), num_rows="dynamic", use_container_width=True, hide_index=True, key="obs")
b1, b2, b3 = st.columns([1, 1, 3])
if b1.button("저장", type="primary"):
    data.to_csv(FILE, index=False, encoding="utf-8-sig")
    st.success("observations.csv에 저장했다.")
b2.download_button("CSV 내보내기", data.to_csv(index=False).encode("utf-8-sig"), "observations.csv", "text/csv")
up = b3.file_uploader("CSV 불러오기 (열 이름이 같아야 한다)", type="csv", label_visibility="collapsed")
if up is not None and st.button("불러온 CSV로 바꾸기"):
    pd.read_csv(up).to_csv(FILE, index=False, encoding="utf-8-sig")
    st.rerun()

# ② 지금 델타로 샀다면
s = stats(data, delta, tp, sl, both, basis)
st.subheader(f"② 지금 델타({delta:+.1%})로 샀다면")
m = st.columns(6)
m[0].metric("체결 / 신호", f"{s['체결']} / {s['신호']}", f"체결률 {s['체결률']:.0%}", delta_color="off")
m[1].metric("승률", f"{s['승률']:.1%}")
m[2].metric("평균 수익", f"{s['평균수익']:+.2%}")
m[3].metric("평균 손실", f"{s['평균손실']:+.2%}")
m[4].metric("손익비", f"{s['손익비']:.2f}배")
m[5].metric("기대값 (건당)", f"{s['기대값']:+.2%}")
st.caption(f"익절 {s['익절']} · 손절 {s['손절']} · 기간청산 {s['기간청산']} · 미정(종가 빈칸) {s['미정']}  |  "
           "기대값 = 승률 × 평균 수익 + (1 − 승률) × 평균 손실")

# ③ 델타별 비교
st.subheader("③ 델타별 비교")
cmp = compare(data, tp, sl, both, basis=basis)
cmp["델타 표시"] = cmp["델타"].map(lambda d: f"{d:+.1%}")
st.bar_chart(cmp.set_index("델타 표시")["기대값"], height=220)
보기 = cmp[["델타 표시", "체결", "체결률", "승률", "평균수익", "평균손실", "손익비", "기대값", "수익률합계"]]
st.dataframe(
    보기.style.format({"체결률": "{:.0%}", "승률": "{:.1%}", "평균수익": "{:+.2%}", "평균손실": "{:+.2%}",
                     "손익비": "{:.2f}", "기대값": "{:+.2%}", "수익률합계": "{:+.1%}"})
    .apply(lambda r: ["background-color:#E8F8EF" if r["델타 표시"] == f"{delta:+.1%}" else "" for _ in r], axis=1),
    hide_index=True, use_container_width=True)
st.caption("델타를 내릴수록 체결은 줄고 승률은 보통 오른다. 올릴수록 체결은 늘지만 선을 깨는 날까지 잡힌다. "
           "체결 수와 기대값이 같이 괜찮은 칸이 내 자리다. 체결이 서너 번뿐이면 믿지 않는다.")

with st.expander("줄마다 판정 보기"):
    d = rows_detail(data, delta, tp, sl, both, basis)
    st.dataframe(d.style.format({"저점 이격률": "{:+.2%}", "수익률": lambda v: "" if pd.isna(v) else f"{v:+.2%}"}),
                 hide_index=True, use_container_width=True)
