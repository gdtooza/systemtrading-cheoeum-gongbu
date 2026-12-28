# [그림 8-2] 리밸런싱 페이지
# 실행: python _figures/fig_8_2_rebalance.py
# 매도·매수·유지 세 표, 예상 금액, 현재/목표 비중 막대, 확인했다 체크·주문 실행.
from __future__ import annotations

import sys
import webbrowser
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_8_2_rebalance.html"
OUT_PLAIN = OUT_DIR / "fig_8_2_rebalance_plain.html"

GREEN = "#03C75A"
BLUE = "#1B6CE3"
TEXT = "#1E1E23"
GRAY = "#8B8F96"
LINE = "#E5E8EB"

# 영구포트폴리오 예시 — 허용폭 ±5%p 기준으로 매도·매수·유지가 한 화면에 보이게
ASSETS = [
    ("KODEX 미국S&P500", 32.4, 25.0, "매도", 18, 2_412_000),
    ("KODEX 골드선물(H)", 17.8, 25.0, "매수", 12, 1_986_000),
    ("KODEX CD금리액티브", 26.1, 25.0, "유지", 0, 0),
    ("TIGER 미국채10년", 23.7, 25.0, "유지", 0, 0),
]

CSS = f"""
* {{ box-sizing: border-box; }}
body {{
  margin: 0; padding: 24px 20px 32px; background: #EEF1F4;
  font-family: "Pretendard", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
  color: {TEXT};
}}
body.solo {{ padding: 16px; background: transparent; }}
.page-title {{
  text-align: center; font-size: 15px; color: #6B7280;
  margin: 0 0 16px; font-weight: 600;
}}
.page-title strong {{ color: {TEXT}; font-size: 18px; }}
.win {{
  max-width: 1080px; margin: 0 auto; background: #fff; border-radius: 12px;
  border: 1px solid #D5DAE0; box-shadow: 0 8px 28px rgba(15,23,42,.10); overflow: hidden;
}}
.chrome {{
  display: flex; align-items: center; gap: 7px;
  padding: 8px 12px; background: #F3F4F6; border-bottom: 1px solid #E5E7EB;
}}
.dot {{ width: 10px; height: 10px; border-radius: 50%; }}
.dot.r {{ background: #FF5F57; }} .dot.y {{ background: #FEBC2E; }} .dot.g {{ background: #28C840; }}
.url {{
  flex: 1; margin-left: 6px; background: #fff; border: 1px solid #E5E7EB;
  border-radius: 6px; padding: 4px 10px; font-size: 11.5px; color: #6B7280;
}}
.app {{ display: flex; min-height: 640px; }}
.side {{
  width: 160px; flex-shrink: 0; padding: 14px 10px; border-right: 1px solid #EEF0F2; font-size: 13px;
}}
.side .nav {{ padding: 7px 10px; border-radius: 8px; margin: 2px 0; color: #4E5968; }}
.side .nav.active {{ background: #E8F8EF; color: {GREEN}; font-weight: 700; }}
.main {{ flex: 1; padding: 16px 18px 20px; }}
h1 {{ margin: 0 0 4px; font-size: 1.5rem; font-weight: 800; letter-spacing: -0.03em; }}
.cap {{ color: {GRAY}; font-size: 12.5px; margin-bottom: 12px; }}
.tabs {{ display: flex; gap: 4px; border-bottom: 1px solid #EEF0F2; margin-bottom: 14px; }}
.tab {{ padding: 8px 12px; font-size: 13.5px; font-weight: 600; color: #6B7280; }}
.tab.on {{ color: {TEXT}; font-weight: 800; border-bottom: 2px solid {GREEN}; }}
.chart {{
  border: 1px solid {LINE}; border-radius: 12px; padding: 12px 14px 8px; margin-bottom: 14px;
}}
.chart-title {{ font-size: 13px; font-weight: 700; margin-bottom: 8px; }}
.bars {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; align-items: end; height: 140px; }}
.bar-col {{ display: flex; flex-direction: column; align-items: center; height: 100%; justify-content: flex-end; }}
.pair {{ display: flex; gap: 4px; align-items: flex-end; height: 110px; }}
.b {{ width: 18px; border-radius: 4px 4px 0 0; }}
.b.cur {{ background: {BLUE}; }}
.b.tgt {{ background: {GREEN}; }}
.nm {{ font-size: 10.5px; color: #4E5968; margin-top: 6px; text-align: center; line-height: 1.25; }}
.legend {{ display: flex; gap: 14px; justify-content: center; font-size: 11.5px; color: #6B7280; margin-top: 6px; }}
.legend i {{ display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 4px; }}
.tables {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; margin-bottom: 14px; }}
.tbl {{
  border: 1px solid {LINE}; border-radius: 12px; overflow: hidden; background: #fff;
}}
.tbl.hl {{ box-shadow: 0 0 0 2px rgba(3,199,90,.28); }}
.tbl h3 {{
  margin: 0; padding: 8px 10px; font-size: 13px; background: #F7F8FA;
  border-bottom: 1px solid {LINE}; letter-spacing: -0.02em;
}}
.tbl h3 small {{ color: {GRAY}; font-weight: 500; margin-left: 4px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
th {{
  text-align: right; padding: 6px 8px; color: #6B7280; font-weight: 600; font-size: 11px;
}}
th:first-child, td:first-child {{ text-align: left; }}
td {{ padding: 6px 8px; border-top: 1px solid #F2F3F5; white-space: nowrap; }}
.empty {{ padding: 16px 8px; text-align: center; color: {GRAY}; font-size: 12px; }}
.foot {{
  display: flex; align-items: center; gap: 14px; padding: 10px 2px 0; flex-wrap: wrap;
}}
.check {{
  display: inline-flex; align-items: center; gap: 8px; font-size: 13.5px; font-weight: 700;
  padding: 6px 10px; border-radius: 8px;
}}
.check.hl {{
  background: rgba(3,199,90,.12); outline: 2px solid {GREEN};
}}
.check .box {{
  width: 16px; height: 16px; border: 1.5px solid #B0B5BB; border-radius: 3px;
  background: #fff; display: inline-flex; align-items: center; justify-content: center;
  font-size: 11px; color: {GREEN}; font-weight: 900;
}}
.check.hl .box {{ border-color: {GREEN}; background: #E8F8EF; }}
.btn {{
  border: none; border-radius: 8px; padding: 8px 16px; font-size: 14px; font-weight: 700;
  background: {GREEN}; color: #fff;
}}
.btn.off {{ background: #D1D5DB; color: #6B7280; }}
.note {{ font-size: 12px; color: {GRAY}; margin-left: auto; }}
"""


def bars_html() -> str:
    cols = []
    for name, cur, tgt, *_ in ASSETS:
        h1 = max(8, int(cur / 40 * 110))
        h2 = max(8, int(tgt / 40 * 110))
        short = name.replace("KODEX ", "").replace("TIGER ", "")
        cols.append(f"""
          <div class="bar-col">
            <div class="pair">
              <div class="b cur" style="height:{h1}px" title="현재 {cur}%"></div>
              <div class="b tgt" style="height:{h2}px" title="목표 {tgt}%"></div>
            </div>
            <div class="nm">{short}<br/>{cur}% / {tgt}%</div>
          </div>""")
    return "".join(cols)


def table_block(title: str, rows: list, *, highlight: bool) -> str:
    cls = "tbl hl" if highlight else "tbl"
    if not rows:
        body = '<div class="empty">없음</div>'
    else:
        def fmt(v):
            return f"{v:,}" if isinstance(v, (int, float)) else str(v)
        tr = "".join(
            f"<tr><td>{n}</td><td style='text-align:right'>{fmt(q)}</td>"
            f"<td style='text-align:right'>{fmt(a)}</td></tr>"
            for n, q, a in rows
        )
        body = f"<table><thead><tr><th>종목</th><th>수량</th><th>예상금액</th></tr></thead><tbody>{tr}</tbody></table>"
    return f'<div class="{cls}"><h3>{title}<small>{len(rows)}종목</small></h3>{body}</div>'


def panel(*, highlight: bool = True) -> str:
    sell = [(n, q, a) for n, _, _, k, q, a in ASSETS if k == "매도"]
    buy = [(n, q, a) for n, _, _, k, q, a in ASSETS if k == "매수"]
    hold_rows = [
        (n.replace("KODEX ", "").replace("TIGER ", ""), "—", "—")
        for n, _, _, k, q, a in ASSETS if k == "유지"
    ]

    check_cls = "check hl" if highlight else "check"
    mark = "✓" if highlight else ""
    return f"""
  <div class="win" id="panel-rebalance">
    <div class="chrome">
      <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
      <div class="url">localhost:8501 · 리밸런싱</div>
    </div>
    <div class="app">
      <aside class="side">
        <div class="nav">홈</div>
        <div class="nav">스크리닝</div>
        <div class="nav active">리밸런싱</div>
        <div class="nav">운영</div>
      </aside>
      <div class="main">
        <h1>리밸런싱</h1>
        <div class="cap">고르는 건 공식이, 주문은 코드가, 마지막 확인은 사람이.</div>
        <div class="tabs">
          <div class="tab on">영구포트폴리오 (국내 ETF)</div>
          <div class="tab">마법공식 (미국 주식)</div>
        </div>
        <div class="chart">
          <div class="chart-title">현재 비중 · 목표 비중</div>
          <div class="bars">{bars_html()}</div>
          <div class="legend"><span><i style="background:{BLUE}"></i>현재</span>
            <span><i style="background:{GREEN}"></i>목표</span></div>
        </div>
        <div class="tables">
          {table_block("매도", sell, highlight=highlight)}
          {table_block("매수", buy, highlight=highlight)}
          {table_block("유지", hold_rows, highlight=highlight)}
        </div>
        <div class="foot">
          <div class="{check_cls}"><span class="box">{mark}</span> 확인했다</div>
          <button class="btn">주문 실행</button>
          <span class="note">매도 먼저 → 체결 확인 → 매수</span>
        </div>
      </div>
    </div>
  </div>"""


def wrap(title: str, body: str, *, solo: bool = False) -> str:
    cls = ' class="solo"' if solo else ""
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<title>{title}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css"/>
<style>{CSS}</style>
</head>
<body{cls}>
{body}
</body>
</html>
"""


def build(*, highlight: bool = True) -> str:
    body = f"""
  <p class="page-title"><strong>[그림 8-2] 리밸런싱 페이지</strong><br/>
    매도·매수·유지 세 표 · 비중 막대 · 확인했다 체크</p>
  {panel(highlight=highlight)}
"""
    return wrap("그림 8-2 리밸런싱 페이지", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    OUT_PLAIN.write_text(build(highlight=False), encoding="utf-8")
    (OUT_DIR / "fig_8_2_panel_rebalance.html").write_text(
        wrap("리밸런싱", panel(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_8_2_panel_rebalance_plain.html").write_text(
        wrap("리밸런싱(원본)", panel(highlight=False), solo=True), encoding="utf-8"
    )
    print(f"HTML: {OUT_HTML}")
    print(f"원본: {OUT_PLAIN}")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
