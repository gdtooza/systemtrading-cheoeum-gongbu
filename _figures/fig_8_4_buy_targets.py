# [그림 8-4] 매수 타점 페이지
# 실행: python _figures/fig_8_4_buy_targets.py
# 기본: fig_8_4_live.json / trading/buy_targets.csv 실데이터. --demo 면 예시(±1% 초록).
# buy_targets 표(종목·매수 목표가·손절가·익절가), 목표가까지 %, 초록 행. 강조: 남은 % 열.
from __future__ import annotations

import json
import sys
import webbrowser
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_8_4_buy_targets.html"
OUT_PLAIN = OUT_DIR / "fig_8_4_buy_targets_plain.html"
LIVE_JSON = OUT_DIR / "fig_8_4_live.json"
LIVE_CSV = Path(__file__).resolve().parent.parent / "trading" / "buy_targets.csv"

GREEN = "#03C75A"
TEXT = "#1E1E23"
GRAY = "#8B8F96"
LINE = "#E5E8EB"

# 폴백 예시: 한 종목은 ±1% 안(초록)
ROWS = [
    ("삼성전자", "005930", 198_400, 196_800, 186_960, 204_672, -0.008),
    ("SK하이닉스", "000660", 1_141_000, 1_098_000, 1_043_100, 1_141_920, -0.038),
    ("NAVER", "035420", 218_500, 205_000, 194_750, 213_200, -0.062),
]
SOURCE = "폴백(예시)"


def load_live() -> None:
    global ROWS, SOURCE
    if LIVE_JSON.exists():
        data = json.loads(LIVE_JSON.read_text(encoding="utf-8"))
        ROWS = [
            (r["종목명"], r["종목코드"], int(r["현재가"]), int(r["매수목표가"]),
             int(r["손절가"]), int(r["익절가"]), float(r["목표가까지"]))
            for r in data
        ]
        SOURCE = f"LS API 실호출 · {LIVE_JSON.name}"
        return
    if LIVE_CSV.exists():
        import pandas as pd
        t = pd.read_csv(LIVE_CSV, dtype={"종목코드": str})
        if "현재가" not in t.columns:
            t["현재가"] = t["종가"]
        if "목표가까지" not in t.columns:
            t["목표가까지"] = t["매수목표가"] / t["현재가"] - 1
        ROWS = [
            (r.종목명, str(r.종목코드), int(r.현재가), int(r.매수목표가),
             int(r.손절가), int(r.익절가), float(r.목표가까지))
            for r in t.itertuples()
        ]
        SOURCE = f"buy_targets.csv 실데이터"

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
  max-width: 980px; margin: 0 auto; background: #fff; border-radius: 12px;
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
.app {{ display: flex; min-height: 420px; }}
.side {{
  width: 160px; flex-shrink: 0; padding: 14px 10px; border-right: 1px solid #EEF0F2; font-size: 13px;
}}
.side .nav {{ padding: 7px 10px; border-radius: 8px; margin: 2px 0; color: #4E5968; }}
.side .nav.active {{ background: #E8F8EF; color: {GREEN}; font-weight: 700; }}
.main {{ flex: 1; padding: 16px 18px 20px; }}
h1 {{ margin: 0 0 4px; font-size: 1.5rem; font-weight: 800; letter-spacing: -0.03em; }}
.cap {{ color: {GRAY}; font-size: 12.5px; margin-bottom: 14px; }}
.inputs {{ display: flex; gap: 10px; margin-bottom: 12px; }}
.inp {{
  border: 1px solid {LINE}; border-radius: 10px; padding: 8px 12px; background: #F7F8FA;
  font-size: 12.5px; min-width: 110px;
}}
.inp b {{ display: block; color: {GRAY}; font-weight: 600; font-size: 11px; margin-bottom: 2px; }}
.btn {{
  border: none; border-radius: 8px; padding: 8px 14px; font-size: 13.5px; font-weight: 700;
  background: {GREEN}; color: #fff; align-self: flex-end; margin-bottom: 2px;
}}
.btn.sec {{ background: #fff; color: #333D4B; border: 1px solid #DADDE1; }}
.wrap {{ border: 1px solid {LINE}; border-radius: 12px; overflow: hidden; }}
table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
th {{
  background: #F7F8FA; color: #6B7280; font-weight: 600; font-size: 12px;
  text-align: right; padding: 9px 10px; border-bottom: 1px solid {LINE}; white-space: nowrap;
}}
th:first-child, td:first-child {{ text-align: left; }}
th.hot, td.hot {{
  background: #E8F8EF;
}}
th.hot.hl {{
  box-shadow: inset 0 0 0 2px {GREEN};
}}
td {{
  text-align: right; padding: 10px 10px; border-bottom: 1px solid #F2F3F5;
  white-space: nowrap; font-variant-numeric: tabular-nums;
}}
tr.near td {{ background: #E8F8EF; }}
tr.near td.hot {{ font-weight: 800; color: #00A84E; }}
td.hot.hl {{
  outline: 2px solid {GREEN}; outline-offset: -2px; font-weight: 800; color: #00A84E;
}}
.name {{ font-weight: 700; display: block; }}
.code {{ display: block; color: #A0A4AB; font-size: 11px; }}
.ok {{
  margin-top: 10px; font-size: 13px; font-weight: 700; color: #00A84E;
  background: #E8F8EF; border-radius: 8px; padding: 8px 12px; display: inline-block;
}}
.note {{ margin-top: 8px; font-size: 12px; color: {GRAY}; }}
"""


def rows_html(*, highlight: bool) -> str:
    out = []
    for name, code, cur, buy, stop, tp, pct in ROWS:
        near = abs(pct) <= 0.01
        tr_cls = "near" if near else ""
        hot_cls = "hot hl" if highlight and near else ("hot" if near or highlight else "hot")
        # always mark the % column as hot for emphasis when highlight
        pct_cls = "hot hl" if highlight else "hot"
        out.append(f"""
          <tr class="{tr_cls}">
            <td><span class="name">{name}</span><span class="code">{code}</span></td>
            <td>{cur:,}</td>
            <td>{buy:,}</td>
            <td>{stop:,}</td>
            <td>{tp:,}</td>
            <td class="{pct_cls}">{pct:+.1%}</td>
          </tr>""")
    return "".join(out)


def panel(*, highlight: bool = True) -> str:
    th_hot = "hot hl" if highlight else "hot"
    near_n = sum(1 for *_, pct in ROWS if abs(pct) <= 0.01)
    ok = (f'<div class="ok">사정권(±1%) 안 종목 {near_n}개 — 초록 행</div>'
          if near_n else
          f'<div class="note">사정권(±1%) 안 종목 없음 · 출처: {SOURCE}</div>')
    return f"""
  <div class="win" id="panel-buy-targets">
    <div class="chrome">
      <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
      <div class="url">localhost:8501 · 매수 타점</div>
    </div>
    <div class="app">
      <aside class="side">
        <div class="nav">홈</div>
        <div class="nav">스크리닝</div>
        <div class="nav active">매수 타점</div>
        <div class="nav">리밸런싱</div>
      </aside>
      <div class="main">
        <h1>매수 타점</h1>
        <div class="cap">계산은 저녁에 코드가, 집행은 낮에 시스템이.</div>
        <div class="inputs">
          <div class="inp"><b>손절 %</b>5.0</div>
          <div class="inp"><b>익절 %</b>4.0</div>
          <div class="inp"><b>엔벨롭 폭 %</b>20.0</div>
          <button class="btn">관심종목 전체 계산</button>
          <button class="btn sec">현재가 갱신</button>
        </div>
        <div class="wrap">
          <table>
            <thead>
              <tr>
                <th>종목</th><th>현재가</th><th>매수목표가</th><th>손절가</th><th>익절가</th>
                <th class="{th_hot}">목표가까지</th>
              </tr>
            </thead>
            <tbody>{rows_html(highlight=highlight)}</tbody>
          </table>
        </div>
        {ok}
        <div class="note">'목표가까지'는 현재가에서 매수 목표가까지 몇 %인지다. ±1% 안은 초록.</div>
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
  <p class="page-title"><strong>[그림 8-4] 매수 타점 페이지</strong><br/>
    buy_targets 표 · 목표가까지 % · 초록 행</p>
  {panel(highlight=highlight)}
"""
    return wrap("그림 8-4 매수 타점 페이지", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if "--demo" not in sys.argv:
        load_live()
    print(f"출처: {SOURCE}")
    for name, code, cur, buy, stop, tp, pct in ROWS:
        print(f"  {name}({code}): 현재 {cur:,} 목표가 {buy:,} 까지 {pct:+.1%}")
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    OUT_PLAIN.write_text(build(highlight=False), encoding="utf-8")
    (OUT_DIR / "fig_8_4_panel_buy_targets.html").write_text(
        wrap("매수 타점", panel(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_8_4_panel_buy_targets_plain.html").write_text(
        wrap("매수 타점(원본)", panel(highlight=False), solo=True), encoding="utf-8"
    )
    print(f"HTML: {OUT_HTML}")
    print(f"원본: {OUT_PLAIN}")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
