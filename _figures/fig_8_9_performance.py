# [그림 8-9] 성과 페이지
# 실행: python _figures/fig_8_9_performance.py
# 월 선택 상자, 전략별 성과 표, 월별 누적 수익금 그래프. 강조: 월 선택, 승률·손익비 열.
from __future__ import annotations

import sys
import webbrowser
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_8_9_performance.html"
OUT_PLAIN = OUT_DIR / "fig_8_9_performance_plain.html"

GREEN = "#03C75A"
BLUE = "#3182F6"
TEXT = "#1E1E23"
GRAY = "#8B8F96"
LINE = "#E5E8EB"

# 전략별 성과 (2026-05)
ROWS = [
    # 매수조건, 매매수, 승률, 평균수익률, 손익비, 총수익금, 실질수익금
    ("7일선", 3, 66.7, 2.33, 1.67, 14_000, 12_840),
    ("15일선", 2, 50.0, 2.00, 2.33, 13_950, 12_710),
    ("엔벨롭하단", 1, 100.0, 4.00, 0.0, 22_400, 21_980),
]

# 월별 누적
MONTHS = ["2026-03", "2026-04", "2026-05"]
CUM = [21_500, 61_560, 111_910]
CUM_NET = [20_100, 58_200, 105_730]

CSS = f"""
* {{ box-sizing: border-box; }}
body {{
  margin: 0; padding: 20px 16px 28px; background: #EEF1F4;
  font-family: "Pretendard", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
  color: {TEXT};
}}
body.solo {{ padding: 16px; background: transparent; }}
.page-title {{
  text-align: center; font-size: 15px; color: #6B7280;
  margin: 0 0 14px; font-weight: 600;
}}
.page-title strong {{ color: {TEXT}; font-size: 18px; }}
.win {{
  max-width: 1000px; margin: 0 auto; background: #fff; border-radius: 12px;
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
.cap {{ color: {GRAY}; font-size: 12px; margin-bottom: 10px; }}
.filters {{ display: flex; gap: 10px; margin-bottom: 12px; align-items: flex-end; }}
.inp {{
  border: 1px solid {LINE}; border-radius: 10px; padding: 7px 12px; background: #F7F8FA;
  font-size: 12.5px; min-width: 130px;
}}
.inp.hl {{
  box-shadow: 0 0 0 2px {GREEN}; border-color: {GREEN}; background: #F0FAF4;
}}
.inp b {{ display: block; color: {GRAY}; font-weight: 600; font-size: 11px; margin-bottom: 2px; }}
.inp .val {{ font-weight: 700; font-size: 14px; }}
.metrics {{
  display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; margin-bottom: 12px;
}}
.metric {{
  border: 1px solid {LINE}; border-radius: 10px; padding: 8px 10px; background: #FAFBFC;
}}
.metric .k {{ font-size: 11px; color: {GRAY}; font-weight: 600; }}
.metric .v {{ font-size: 15px; font-weight: 800; margin-top: 2px; font-variant-numeric: tabular-nums; }}
h2 {{ margin: 0 0 8px; font-size: 14px; font-weight: 800; }}
.wrap {{ border: 1px solid {LINE}; border-radius: 10px; overflow: hidden; margin-bottom: 12px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
th {{
  background: #F7F8FA; color: #6B7280; font-weight: 600; font-size: 11.5px;
  text-align: right; padding: 7px 9px; border-bottom: 1px solid {LINE}; white-space: nowrap;
}}
th:first-child, td:first-child {{ text-align: left; }}
th.hot {{ background: #E8F8EF; color: #00A84E; }}
th.hot.hl {{ box-shadow: inset 0 0 0 2px {GREEN}; }}
td {{
  text-align: right; padding: 8px 9px; border-bottom: 1px solid #F2F3F5;
  white-space: nowrap; font-variant-numeric: tabular-nums;
}}
td.hot {{ background: #F0FAF4; font-weight: 700; color: #00A84E; }}
td.hot.hl {{ outline: 2px solid {GREEN}; outline-offset: -2px; }}
.chart-box {{
  border: 1px solid {LINE}; border-radius: 10px; padding: 10px 12px 6px; margin-bottom: 4px;
}}
.chart-box h2 {{ margin-bottom: 4px; }}
.legend {{
  display: flex; gap: 14px; font-size: 11.5px; color: {GRAY}; margin-bottom: 6px;
}}
.legend span::before {{
  content: ""; display: inline-block; width: 14px; height: 3px; margin-right: 5px;
  vertical-align: middle; border-radius: 2px;
}}
.legend .g::before {{ background: {GREEN}; }}
.legend .b::before {{ background: {BLUE}; border-top: 1.5px dotted {BLUE}; height: 0; }}
svg.line {{ width: 100%; height: 160px; display: block; }}
.note {{ font-size: 11.5px; color: {GRAY}; margin-top: 6px; }}
"""


def rows_html(*, highlight: bool) -> str:
    out = []
    for name, n, wr, avg, pl, tot, net in ROWS:
        hot = "hot hl" if highlight else "hot"
        pl_s = f"{pl:.2f}" if pl else "—"
        out.append(f"""
          <tr>
            <td><b>{name}</b></td>
            <td>{n}</td>
            <td class="{hot}">{wr:.1f}</td>
            <td>{avg:+.2f}</td>
            <td class="{hot}">{pl_s}</td>
            <td>{tot:,}</td>
            <td>{net:,}</td>
          </tr>""")
    return "".join(out)


def line_svg() -> str:
    # plot area
    W, H, pad_l, pad_r, pad_t, pad_b = 900, 160, 48, 16, 12, 28
    xs = [pad_l + i * (W - pad_l - pad_r) / (len(MONTHS) - 1) for i in range(len(MONTHS))]
    ymin, ymax = 0, max(CUM) * 1.15

    def y(v: float) -> float:
        return pad_t + (1 - (v - ymin) / (ymax - ymin)) * (H - pad_t - pad_b)

    def path(vals: list[int]) -> str:
        return " ".join(f"{'M' if i == 0 else 'L'}{xs[i]:.1f},{y(v):.1f}" for i, v in enumerate(vals))

    dots_g = "".join(
        f'<circle cx="{xs[i]:.1f}" cy="{y(v):.1f}" r="4" fill="{GREEN}"/>' for i, v in enumerate(CUM)
    )
    dots_b = "".join(
        f'<circle cx="{xs[i]:.1f}" cy="{y(v):.1f}" r="3.5" fill="{BLUE}"/>' for i, v in enumerate(CUM_NET)
    )
    labels = "".join(
        f'<text x="{xs[i]:.1f}" y="{H - 8}" text-anchor="middle" font-size="11" fill="{GRAY}">{m}</text>'
        for i, m in enumerate(MONTHS)
    )
    # highlight May with dashed vertical
    vx = xs[-1]
    return f"""
    <svg class="line" viewBox="0 0 {W} {H}" preserveAspectRatio="none">
      <line x1="{pad_l}" y1="{y(0)}" x2="{W - pad_r}" y2="{y(0)}" stroke="#EEF0F2"/>
      <path d="{path(CUM)}" fill="none" stroke="{GREEN}" stroke-width="3"/>
      <path d="{path(CUM_NET)}" fill="none" stroke="{BLUE}" stroke-width="2" stroke-dasharray="5 4"/>
      {dots_g}{dots_b}
      <line x1="{vx}" y1="{pad_t}" x2="{vx}" y2="{H - pad_b}" stroke="#ADB3BA" stroke-dasharray="4 3"/>
      {labels}
    </svg>"""


def panel(*, highlight: bool = True) -> str:
    th = "hot hl" if highlight else "hot"
    inp_cls = "inp hl" if highlight else "inp"
    return f"""
  <div class="win" id="panel-performance">
    <div class="chrome">
      <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
      <div class="url">localhost:8501 · 전략 성과</div>
    </div>
    <div class="app">
      <aside class="side">
        <div class="nav">홈</div>
        <div class="nav">스크리닝</div>
        <div class="nav active">전략 성과</div>
        <div class="nav">리밸런싱</div>
      </aside>
      <div class="main">
        <h1>전략 성과</h1>
        <div class="cap">월간 리뷰도 화면으로. 매달 같은 프롬프트를 칠 필요가 없어진다.</div>
        <div class="filters">
          <div class="{inp_cls}"><b>월 선택</b><div class="val">2026-05 ▾</div></div>
          <div class="inp"><b>매수조건 필터</b><div class="val">전체</div></div>
        </div>
        <div class="metrics">
          <div class="metric"><div class="k">매매 수</div><div class="v">6</div></div>
          <div class="metric"><div class="k">승률</div><div class="v">66.7%</div></div>
          <div class="metric"><div class="k">손익비</div><div class="v">1.89배</div></div>
          <div class="metric"><div class="k">총 수익금</div><div class="v">50,350원</div></div>
          <div class="metric"><div class="k">실질 수익</div><div class="v">47,530원</div></div>
        </div>
        <h2>전략별 성과</h2>
        <div class="wrap">
          <table>
            <thead>
              <tr>
                <th>매수조건</th><th>매매수</th>
                <th class="{th}">승률(%)</th>
                <th>평균수익률(%)</th>
                <th class="{th}">손익비</th>
                <th>총수익금</th><th>실질수익금</th>
              </tr>
            </thead>
            <tbody>{rows_html(highlight=highlight)}</tbody>
          </table>
        </div>
        <div class="chart-box">
          <h2>월별 누적 수익금</h2>
          <div class="legend"><span class="g">누적 수익금</span><span class="b">누적 실질수익</span></div>
          {line_svg()}
        </div>
        <div class="note">수수료 0.015% · 매도세 0.20% 반영. 실질 = 수익금 − 비용.</div>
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
  <p class="page-title"><strong>[그림 8-9] 성과 페이지</strong><br/>
    월 선택 · 전략별 성과 표 · 월별 누적 수익금</p>
  {panel(highlight=highlight)}
"""
    return wrap("그림 8-9 성과 페이지", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    OUT_PLAIN.write_text(build(highlight=False), encoding="utf-8")
    (OUT_DIR / "fig_8_9_panel_performance.html").write_text(
        wrap("전략 성과", panel(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_8_9_panel_performance_plain.html").write_text(
        wrap("전략 성과(원본)", panel(highlight=False), solo=True), encoding="utf-8"
    )
    print(f"HTML: {OUT_HTML}")
    print(f"원본: {OUT_PLAIN}")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
