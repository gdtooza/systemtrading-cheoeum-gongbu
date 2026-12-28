# 대시보드 공통 디자인 — 네이버페이 증권 스타일 (흰 바탕, 초록 포인트, 상승 빨강·하락 파랑)
# 기본 색·폰트·모서리는 .streamlit/config.toml에 있다. 여기는 테마 설정으로 안 되는 부분만 CSS로 손본다.
# 모든 화면 맨 위(require_password 다음)에서 apply()를 부른다.
from html import escape

import streamlit as st

GREEN = "#03C75A"
UP = "#E5282E"          # 한국 증시 관례: 상승 빨강
DOWN = "#1B6CE3"        # 하락 파랑
TEXT = "#1E1E23"
GRAY = "#8B8F96"
LINE = "#E5E8EB"

CSS = f"""
<style>
[data-testid="stAppDeployButton"] {{ display: none; }}
header[data-testid="stHeader"] {{ background: rgba(255,255,255,.96); border-bottom: 1px solid #EEF0F2; }}
[data-testid="stMainBlockContainer"] {{ padding-top: 4.2rem; padding-bottom: 3rem; max-width: 1360px; }}
h1, h2, h3 {{ letter-spacing: -0.03em; color: {TEXT}; }}
[data-testid="stCaptionContainer"] {{ color: {GRAY}; }}
hr {{ margin: 0.8rem 0 1.2rem; border-color: #EEF0F2; }}

[data-testid="stMetric"] {{ background: #fff; border: 1px solid {LINE}; border-radius: 12px; padding: 14px 18px; }}
[data-testid="stMetricLabel"] p {{ color: #6B7280; font-size: 13px; }}

[data-testid="stSidebarNav"] a {{ border-radius: 8px; margin: 1px 0; }}
[data-testid="stSidebarNav"] a span, [data-testid="stSidebarNav"] a p {{ color: #4E5968; font-size: 14px; }}
[data-testid="stSidebarNav"] a:hover {{ background: #F5F6F8; }}
[data-testid="stSidebarNav"] a[aria-current="page"] {{ background: #E8F8EF; }}
[data-testid="stSidebarNav"] a[aria-current="page"] span,
[data-testid="stSidebarNav"] a[aria-current="page"] p {{ color: {GREEN}; font-weight: 700; }}
[data-testid="stNavSectionHeader"] {{
  font-size: 11px; font-weight: 800; color: #8B8F96; letter-spacing: 0.06em;
  margin: 14px 0 4px; padding: 0 8px;
}}

button[data-baseweb="tab"] p {{ font-size: 15px; font-weight: 600; }}
button[data-baseweb="tab"][aria-selected="true"] p {{ color: {TEXT}; font-weight: 800; }}
button[kind="secondary"] {{ background: #fff; border-color: #DADDE1; color: #333D4B; }}
.stButton button p {{ white-space: nowrap; }}

.nv-top {{ display: flex; align-items: center; gap: 10px; margin: 0 0 4px; }}
.nv-logo {{ width: 30px; height: 30px; border-radius: 8px; background: {GREEN}; color: #fff; font-weight: 900;
            display: inline-flex; align-items: center; justify-content: center; font-size: 16px; }}
.nv-brand {{ font-size: 22px; font-weight: 800; letter-spacing: -0.04em; color: {TEXT}; }}
.nv-time {{ margin-left: auto; color: {GRAY}; font-size: 13px; }}
.nv-pill {{ display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 12px; font-weight: 700; }}
.nv-pill.green {{ background: #E8F8EF; color: #00A84E; }}
.nv-pill.red {{ background: #FDECEC; color: {UP}; }}
.nv-pill.gray {{ background: #F2F3F5; color: #6B7280; }}

.nv-sec {{ display: flex; align-items: baseline; gap: 8px; font-size: 17px; font-weight: 800;
           letter-spacing: -0.03em; color: {TEXT}; margin: 2px 0 10px; }}
.nv-sec small {{ font-size: 12px; font-weight: 500; color: {GRAY}; }}

.nv-tiles {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; margin-bottom: 18px; }}
.nv-tile {{ border: 1px solid {LINE}; border-radius: 12px; padding: 12px 14px; background: #fff; }}
.nv-tile .l {{ font-size: 12.5px; color: #6B7280; font-weight: 600; }}
.nv-tile .v {{ font-size: 19px; font-weight: 800; letter-spacing: -0.03em; margin-top: 4px; color: {TEXT};
               white-space: nowrap; }}
.nv-tile .s {{ font-size: 12.5px; font-weight: 600; margin-top: 2px; }}

.nv-wrap {{ border: 1px solid {LINE}; border-radius: 12px; overflow: auto; }}
.nv-table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; }}
.nv-table th {{ position: sticky; top: 0; background: #F7F8FA; color: #6B7280; font-weight: 600; font-size: 12.5px;
               text-align: right; padding: 9px 10px; border-bottom: 1px solid {LINE}; white-space: nowrap; }}
.nv-table td {{ text-align: right; padding: 10px 10px; border-bottom: 1px solid #F2F3F5; white-space: nowrap;
               font-variant-numeric: tabular-nums; }}
.nv-table th:first-child, .nv-table td:first-child {{ text-align: left; }}
.nv-table tr:last-child td {{ border-bottom: none; }}
.nv-table tr:hover td {{ background: #FAFBFC; }}
.nv-table .name {{ font-weight: 700; color: {TEXT}; }}
.nv-table .code {{ display: block; color: #A0A4AB; font-size: 11.5px; }}

.nv-list .row {{ display: flex; justify-content: space-between; align-items: center; padding: 9px 2px;
                border-bottom: 1px solid #F2F3F5; font-size: 13.5px; }}
.nv-list .row:last-child {{ border-bottom: none; }}
.nv-list .nm {{ font-weight: 700; color: {TEXT}; }}
.nv-list .sub {{ color: {GRAY}; font-size: 12px; }}
.nv-list .rt {{ text-align: right; font-weight: 700; }}
.nv-empty {{ color: {GRAY}; font-size: 13px; padding: 18px 0; text-align: center; }}

@media (max-width: 1279px) {{
  [data-testid="stHorizontalBlock"]:has(.nv-tiles) {{ flex-direction: column-reverse; }}
  [data-testid="stHorizontalBlock"]:has(.nv-tiles) > [data-testid="stColumn"] {{ width: 100% !important; flex: 1 1 100% !important; }}
}}
</style>
"""


def apply():
    st.html(CSS)


def 색(v: float) -> str:
    return UP if v > 0 else (DOWN if v < 0 else TEXT)


def 등락(v: float, 글: str) -> str:
    """부호에 맞춰 ▲/▼와 색을 붙인 HTML 조각."""
    표시 = ("▲ " if v > 0 else "▼ " if v < 0 else "") + 글
    return f'<span style="color:{색(v)}">{escape(표시)}</span>'


def 머리말(제목: str, 배지: str = "", 배지색: str = "green", 오른쪽: str = ""):
    배지_html = f'<span class="nv-pill {배지색}">{escape(배지)}</span>' if 배지 else ""
    st.html(f'<div class="nv-top"><span class="nv-logo">A</span><span class="nv-brand">{escape(제목)}</span>'
            f'{배지_html}<span class="nv-time">{escape(오른쪽)}</span></div>')


def 소제목(제목: str, 보조: str = ""):
    st.html(f'<div class="nv-sec">{escape(제목)}<small>{escape(보조)}</small></div>')


def 타일(항목: list[tuple[str, str, str]]):
    """[(이름, 값, 아래줄 HTML), ...] — 아래줄은 등락() 결과처럼 이미 HTML인 문자열."""
    칸 = "".join(f'<div class="nv-tile"><div class="l">{escape(l)}</div><div class="v">{escape(v)}</div>'
                f'<div class="s">{s}</div></div>' for l, v, s in 항목)
    st.html(f'<div class="nv-tiles">{칸}</div>')


def 표(머리: list[str], 행들: list[list[str]], 높이: int = 0):
    """칸 내용은 이미 HTML(escape 끝난 것)이어야 한다. 높이를 주면 그 안에서 스크롤."""
    th = "".join(f"<th>{escape(h)}</th>" for h in 머리)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in 행들)
    스타일 = f' style="max-height:{높이}px"' if 높이 else ""
    st.html(f'<div class="nv-wrap"{스타일}><table class="nv-table"><thead><tr>{th}</tr></thead>'
            f'<tbody>{tr}</tbody></table></div>')
