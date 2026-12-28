# [그림 9-6] 비상 청산 버튼과 확인 창
# 실행: python _figures/fig_9_6_panic.py
# 홈 하단 빨간 버튼, 확인 창(보유 목록 + '청산' 입력). 강조: 입력란.
from __future__ import annotations

import sys
import webbrowser
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_9_6_panic.html"
OUT_PLAIN = OUT_DIR / "fig_9_6_panic_plain.html"

GREEN = "#03C75A"
RED = "#E5282E"
TEXT = "#1E1E23"
GRAY = "#8B8F96"
LINE = "#E5E8EB"

HOLDINGS = [
    ("삼성전자", "005930", 10, 10, 2.5),
    ("SK하이닉스", "000660", 5, 5, -1.8),
    ("NAVER", "035420", 3, 3, 4.2),
]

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
.split {{
  display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 16px;
  max-width: 1100px; margin: 0 auto; align-items: start;
}}
.win {{
  background: #fff; border-radius: 12px;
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
  width: 120px; flex-shrink: 0; padding: 10px 8px; border-right: 1px solid #EEF0F2; font-size: 12px;
}}
.side .nav {{ padding: 6px 8px; border-radius: 8px; margin: 1px 0; color: #4E5968; }}
.side .nav.active {{ background: #E8F8EF; color: {GREEN}; font-weight: 700; }}
.main {{ flex: 1; padding: 12px 14px 14px; }}
h1 {{ margin: 0 0 2px; font-size: 1.25rem; font-weight: 800; letter-spacing: -0.03em; }}
.cap {{ color: {GRAY}; font-size: 11.5px; margin-bottom: 10px; }}
.mini {{
  border: 1px solid {LINE}; border-radius: 10px; padding: 8px 10px; margin-bottom: 8px;
  background: #FAFBFC; font-size: 12px; color: #4E5968;
}}
.mini b {{ color: {TEXT}; }}
.section {{ margin-top: 10px; }}
.section h2 {{ margin: 0 0 6px; font-size: 13px; font-weight: 800; }}
.warn {{
  background: #FDECEC; border: 1.5px solid {RED}; border-radius: 10px;
  padding: 10px 12px; font-size: 12px; color: #B42318; font-weight: 600; margin-bottom: 8px;
}}
.btn-red {{
  display: block; width: 100%; text-align: center; border: none; border-radius: 10px;
  padding: 12px 14px; font-size: 15px; font-weight: 800; background: {RED}; color: #fff;
  letter-spacing: -0.02em;
}}
.btn-red.hl {{ box-shadow: 0 0 0 3px rgba(229,40,46,.35); }}
.note {{ font-size: 11px; color: {GRAY}; margin-top: 6px; }}
.dialog {{
  background: #fff; border-radius: 14px; border: 1px solid #D5DAE0;
  box-shadow: 0 16px 40px rgba(15,23,42,.18); overflow: hidden;
}}
.dialog .hd {{
  padding: 12px 14px; border-bottom: 1px solid {LINE}; font-weight: 800; font-size: 15px;
  display: flex; justify-content: space-between; align-items: center;
}}
.dialog .hd .x {{ color: {GRAY}; font-weight: 600; font-size: 18px; }}
.dialog .bd {{ padding: 12px 14px 14px; }}
.dialog .err {{
  background: #FDECEC; color: #B42318; border-radius: 8px; padding: 8px 10px;
  font-size: 12px; font-weight: 600; margin-bottom: 10px;
}}
table {{ width: 100%; border-collapse: collapse; font-size: 12px; margin-bottom: 12px; }}
th {{
  background: #F7F8FA; color: #6B7280; font-weight: 600; font-size: 11px;
  text-align: right; padding: 6px 8px; border-bottom: 1px solid {LINE};
}}
th:first-child, td:first-child {{ text-align: left; }}
td {{
  text-align: right; padding: 7px 8px; border-bottom: 1px solid #F2F3F5;
  font-variant-numeric: tabular-nums;
}}
.field {{ margin-bottom: 10px; }}
.field label {{ display: block; font-size: 12px; font-weight: 700; margin-bottom: 4px; }}
.field .box {{
  border: 1.5px solid {LINE}; border-radius: 10px; padding: 10px 12px;
  background: #fff; font-size: 14px; color: #A0A4AB;
}}
.field .box.hl {{
  border-color: {RED}; box-shadow: 0 0 0 3px rgba(229,40,46,.22);
  color: {TEXT}; font-weight: 700;
}}
.field .hint {{ font-size: 11px; color: {GRAY}; margin-top: 4px; }}
.btn-go {{
  display: block; width: 100%; text-align: center; border: none; border-radius: 10px;
  padding: 11px 14px; font-size: 14px; font-weight: 800; background: {RED}; color: #fff;
}}
.btn-go.dim {{ opacity: .45; }}
.lbl {{
  display: inline-block; font-size: 11px; font-weight: 700; color: {GRAY};
  margin-bottom: 6px; letter-spacing: 0.02em;
}}
"""


def holdings_rows() -> str:
    return "".join(
        f"<tr><td><b>{n}</b></td><td>{c}</td><td>{q}</td><td>{a}</td>"
        f"<td style='color:{'#E5282E' if r > 0 else '#1B6CE3'}'>{r:+.1f}%</td></tr>"
        for n, c, q, a, r in HOLDINGS
    )


def panel_home(*, highlight: bool = True) -> str:
    btn = "btn-red hl" if highlight else "btn-red"
    return f"""
  <div class="win" id="panel-home">
    <div class="chrome">
      <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
      <div class="url">localhost:8501 · 홈</div>
    </div>
    <div class="app">
      <aside class="side">
        <div class="nav active">홈</div>
        <div class="nav">스크리닝</div>
        <div class="nav">운영</div>
      </aside>
      <div class="main">
        <h1>자동매매 시스템</h1>
        <div class="cap">모의투자 · 비밀번호로 보호된 화면</div>
        <div class="mini"><b>내 계좌</b> · 추정순자산 12,450,000원 · 보유 3종목</div>
        <div class="mini"><b>매매 제어</b> · 상태 ○ 정지</div>
        <div class="section">
          <h2>비상 전략 청산</h2>
          <div class="warn">시스템이 이상하게 도는데 원인을 모를 때, 큰 악재가 터졌을 때만 쓴다.</div>
          <button class="{btn}">비상 전략 청산</button>
          <div class="note">누르면 확인 창 → 보유 목록 → '청산' 입력 → panic_sell</div>
        </div>
      </div>
    </div>
  </div>"""


def panel_dialog(*, highlight: bool = True) -> str:
    box = "box hl" if highlight else "box"
    return f"""
  <div class="dialog" id="panel-dialog">
    <div class="hd">비상 전략 청산 확인 <span class="x">×</span></div>
    <div class="bd">
      <div class="err">보유 종목 전체를 시장가로 판다. 먼저 '매매 중지'로 전략을 멈춰 두자.</div>
      <table>
        <thead>
          <tr><th>종목명</th><th>종목코드</th><th>잔고</th><th>매도가능</th><th>수익률</th></tr>
        </thead>
        <tbody>{holdings_rows()}</tbody>
      </table>
      <div class="field">
        <label>확인 문구</label>
        <div class="{box}">청산</div>
        <div class="hint">그대로 '청산'이라고 입력해야 버튼이 살아난다.</div>
      </div>
      <button class="btn-go">전량 시장가 매도 실행</button>
    </div>
  </div>"""


def panel(*, highlight: bool = True) -> str:
    return f"""
  <div class="split" id="panel-panic">
    <div>
      <div class="lbl">① 홈 하단 빨간 버튼</div>
      {panel_home(highlight=highlight)}
    </div>
    <div>
      <div class="lbl">② 확인 창 · 입력란 강조</div>
      {panel_dialog(highlight=highlight)}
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
  <p class="page-title"><strong>[그림 9-6] 비상 청산 버튼과 확인 창</strong><br/>
    홈 하단 빨간 버튼 · 보유 목록 · '청산' 입력</p>
  {panel(highlight=highlight)}
"""
    return wrap("그림 9-6 비상 청산", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    OUT_PLAIN.write_text(build(highlight=False), encoding="utf-8")
    (OUT_DIR / "fig_9_6_panel_home.html").write_text(
        wrap("홈 비상 버튼", panel_home(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_9_6_panel_home_plain.html").write_text(
        wrap("홈 비상 버튼(원본)", panel_home(highlight=False), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_9_6_panel_dialog.html").write_text(
        wrap("확인 창", panel_dialog(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_9_6_panel_dialog_plain.html").write_text(
        wrap("확인 창(원본)", panel_dialog(highlight=False), solo=True), encoding="utf-8"
    )
    print(f"HTML: {OUT_HTML}")
    print(f"원본: {OUT_PLAIN}")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
