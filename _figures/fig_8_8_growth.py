# [그림 8-8] 스크리닝 페이지의 성장주 탭
# 실행: python _figures/fig_8_8_growth.py
# 통과 종목 표, 한 종목 3개년 막대그래프, 관심종목에 추가. 강조: 표, 막대그래프.
from __future__ import annotations

import sys
import webbrowser
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_8_8_growth.html"
OUT_PLAIN = OUT_DIR / "fig_8_8_growth_plain.html"

GREEN = "#03C75A"
TEXT = "#1E1E23"
GRAY = "#8B8F96"
LINE = "#E5E8EB"

# growth_screener.csv 예시 (통과 종목)
ROWS = [
    # 선택, 코드, 이름, 시장, 기준연도, 매출당기(억), 영업당기(억), ROE%
    (True, "005930", "삼성전자", "코스피", 2024, 300_871, 32_726, 9.2),
    (False, "000660", "SK하이닉스", "코스피", 2024, 66_193, 19_237, 18.4),
    (False, "035420", "NAVER", "코스피", 2024, 10_738, 1_981, 7.1),
    (False, "051910", "LG화학", "코스피", 2024, 48_906, 2_352, 4.8),
]

# 선택 종목(삼성전자) 3개년 — 억 원 / %
YEARS = ["2022", "2023", "2024"]
REV = [302_231, 258_935, 300_871]
OP = [43_377, 6_567, 32_726]
ROE = [17.1, 4.0, 9.2]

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
  max-width: 1040px; margin: 0 auto; background: #fff; border-radius: 12px;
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
.app {{ display: flex; }}
.side {{
  width: 140px; flex-shrink: 0; padding: 10px 8px; border-right: 1px solid #EEF0F2; font-size: 12.5px;
}}
.side .nav {{ padding: 6px 8px; border-radius: 8px; margin: 1px 0; color: #4E5968; }}
.side .nav.active {{ background: #E8F8EF; color: {GREEN}; font-weight: 700; }}
.main {{ flex: 1; padding: 12px 14px 14px; }}
h1 {{ margin: 0 0 2px; font-size: 1.35rem; font-weight: 800; letter-spacing: -0.03em; }}
.cap {{ color: {GRAY}; font-size: 12px; margin-bottom: 8px; }}
.tabs {{ display: flex; gap: 2px; border-bottom: 1px solid {LINE}; margin-bottom: 10px; }}
.tab {{
  padding: 6px 12px; font-size: 12.5px; color: #6B7280; border-bottom: 2px solid transparent;
}}
.tab.active {{ color: {GREEN}; font-weight: 700; border-bottom-color: {GREEN}; }}
.filecap {{ font-size: 11.5px; color: {GRAY}; margin-bottom: 6px; }}
.wrap {{
  border: 1px solid {LINE}; border-radius: 10px; overflow: hidden; margin-bottom: 10px;
}}
.wrap.hl {{
  box-shadow: 0 0 0 2px {GREEN}; border-color: {GREEN};
}}
table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
th {{
  background: #F7F8FA; color: #6B7280; font-weight: 600; font-size: 11px;
  text-align: right; padding: 6px 8px; border-bottom: 1px solid {LINE}; white-space: nowrap;
}}
th:first-child, th:nth-child(2), th:nth-child(3), th:nth-child(4),
td:first-child, td:nth-child(2), td:nth-child(3), td:nth-child(4) {{ text-align: left; }}
td {{
  text-align: right; padding: 6px 8px; border-bottom: 1px solid #F2F3F5;
  white-space: nowrap; font-variant-numeric: tabular-nums;
}}
tr.sel td {{ background: #F0FAF4; }}
.name {{ font-weight: 700; }}
.code {{ color: #A0A4AB; font-size: 11px; margin-left: 4px; }}
.check {{
  width: 15px; height: 15px; border: 1.5px solid #ADB3BA; border-radius: 3px;
  display: inline-block; vertical-align: middle;
}}
.check.on {{ background: {GREEN}; border-color: {GREEN}; position: relative; }}
.check.on::after {{
  content: ""; position: absolute; left: 3.5px; top: 0.5px;
  width: 5px; height: 8px; border: solid #fff; border-width: 0 2px 2px 0;
  transform: rotate(45deg);
}}
.pick {{
  display: flex; align-items: center; gap: 8px; margin-bottom: 8px; font-size: 12.5px;
}}
.pick select {{
  border: 1px solid {LINE}; border-radius: 8px; padding: 5px 8px; background: #F7F8FA;
  font-size: 12.5px; min-width: 140px;
}}
.charts {{
  display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8px; margin-bottom: 10px;
}}
.charts.hl .chart {{
  box-shadow: 0 0 0 2px {GREEN}; border-color: {GREEN};
}}
.chart {{
  border: 1px solid {LINE}; border-radius: 10px; padding: 8px 10px 6px; background: #fff;
}}
.chart h3 {{ margin: 0 0 6px; font-size: 12.5px; font-weight: 700; }}
.chart .unit {{ color: {GRAY}; font-weight: 500; font-size: 10.5px; }}
.bars {{
  display: flex; align-items: flex-end; justify-content: space-around;
  height: 96px; padding: 0 2px; border-bottom: 1px solid #EEF0F2;
}}
.barcol {{ display: flex; flex-direction: column; align-items: center; width: 28%; }}
.bar {{
  width: 100%; max-width: 36px; background: {GREEN}; border-radius: 4px 4px 0 0;
  min-height: 4px;
}}
.barlab {{ margin-top: 4px; font-size: 10.5px; color: {GRAY}; }}
.barval {{ font-size: 10px; color: #4E5968; margin-bottom: 2px; font-variant-numeric: tabular-nums; }}
.actions {{
  display: flex; gap: 8px; align-items: flex-end; flex-wrap: wrap;
}}
.inp {{
  border: 1px solid {LINE}; border-radius: 8px; padding: 6px 10px; background: #F7F8FA;
  font-size: 12px; min-width: 110px;
}}
.inp b {{ display: block; color: {GRAY}; font-weight: 600; font-size: 10.5px; margin-bottom: 1px; }}
.btn {{
  border: none; border-radius: 8px; padding: 8px 12px; font-size: 13px; font-weight: 700;
  background: {GREEN}; color: #fff;
}}
"""


def fmt_억(n: int) -> str:
    return f"{n:,}"


def rows_html() -> str:
    out = []
    for sel, code, name, mkt, yr, rev, op, roe in ROWS:
        tr = ' class="sel"' if sel else ""
        chk = "check on" if sel else "check"
        out.append(f"""
          <tr{tr}>
            <td><span class="{chk}"></span></td>
            <td>{code}</td>
            <td><span class="name">{name}</span></td>
            <td>{mkt}</td>
            <td>{yr}</td>
            <td>{fmt_억(rev)}</td>
            <td>{fmt_억(op)}</td>
            <td>{roe:.1f}</td>
          </tr>""")
    return "".join(out)


def bars_html(values: list[float], *, is_pct: bool = False) -> str:
    mx = max(values) or 1
    parts = []
    for y, v in zip(YEARS, values):
        h = max(8, int(v / mx * 100))
        lab = f"{v:.1f}" if is_pct else f"{v/1000:.0f}조" if v >= 1000 else f"{v:,.0f}"
        if is_pct:
            lab = f"{v:.1f}%"
        elif v >= 10_000:
            lab = f"{v/10_000:.1f}조"
        else:
            lab = f"{v:,}"
        parts.append(f"""
          <div class="barcol">
            <div class="barval">{lab}</div>
            <div class="bar" style="height:{h}px"></div>
            <div class="barlab">{y}</div>
          </div>""")
    return "".join(parts)


def panel(*, highlight: bool = True) -> str:
    wrap_cls = "wrap hl" if highlight else "wrap"
    charts_cls = "charts hl" if highlight else "charts"
    return f"""
  <div class="win" id="panel-growth">
    <div class="chrome">
      <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
      <div class="url">localhost:8501 · 스크리닝 · 성장주</div>
    </div>
    <div class="app">
      <aside class="side">
        <div class="nav">홈</div>
        <div class="nav active">스크리닝</div>
        <div class="nav">매수 타점</div>
        <div class="nav">리밸런싱</div>
      </aside>
      <div class="main">
        <h1>스크리닝</h1>
        <div class="cap">스크리너가 1차로 거르고, 사람이 화면에서 2차로 고른다.</div>
        <div class="tabs">
          <div class="tab">거래대금 상위</div>
          <div class="tab">마법공식</div>
          <div class="tab active">성장주</div>
        </div>
        <div class="filecap">growth_screener.csv — 통과 {len(ROWS)}종목 · 수정 시각 2025-11-15 18:40</div>
        <div class="{wrap_cls}">
          <table>
            <thead>
              <tr>
                <th>선택</th><th>종목코드</th><th>종목명</th><th>시장</th><th>기준연도</th>
                <th>매출액(당기)</th><th>영업이익(당기)</th><th>ROE(당기,%)</th>
              </tr>
            </thead>
            <tbody>{rows_html()}</tbody>
          </table>
        </div>
        <div class="pick">
          <span>그래프 볼 종목</span>
          <select><option selected>삼성전자</option><option>SK하이닉스</option><option>NAVER</option></select>
        </div>
        <div class="{charts_cls}">
          <div class="chart">
            <h3>매출액 <span class="unit">(억 원)</span></h3>
            <div class="bars">{bars_html(REV)}</div>
          </div>
          <div class="chart">
            <h3>영업이익 <span class="unit">(억 원)</span></h3>
            <div class="bars">{bars_html(OP)}</div>
          </div>
          <div class="chart">
            <h3>ROE <span class="unit">(%)</span></h3>
            <div class="bars">{bars_html(ROE, is_pct=True)}</div>
          </div>
        </div>
        <div class="actions">
          <div class="inp"><b>매수조건</b>7일선</div>
          <div class="inp"><b>투입금액(원)</b>1,000,000</div>
          <button class="btn">관심종목에 추가 (1개)</button>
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
  <p class="page-title"><strong>[그림 8-8] 스크리닝 페이지의 성장주 탭</strong><br/>
    통과 종목 표 · 3개년 막대그래프 · 관심종목에 추가</p>
  {panel(highlight=highlight)}
"""
    return wrap("그림 8-8 성장주 탭", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    OUT_PLAIN.write_text(build(highlight=False), encoding="utf-8")
    (OUT_DIR / "fig_8_8_panel_growth.html").write_text(
        wrap("성장주 탭", panel(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_8_8_panel_growth_plain.html").write_text(
        wrap("성장주 탭(원본)", panel(highlight=False), solo=True), encoding="utf-8"
    )
    print(f"HTML: {OUT_HTML}")
    print(f"원본: {OUT_PLAIN}")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
