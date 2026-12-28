# [그림 6-22] 시스템 실행 구조 — main.py + dashboard.py
# 실행: python _figures/fig_6_22_system.py
# 왼쪽: python main.py 로그, 오른쪽: streamlit run + 브라우저 미니뷰를 한 장 HTML로 만든다.
from __future__ import annotations

import json
import sys
import webbrowser
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "trading"))

from get_holdings import get_holdings  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_6_22_system.html"
OUT_JSON = OUT_DIR / "fig_6_22_data.json"
PANELS = {
    "main": OUT_DIR / "fig_6_22_panel_main.html",
    "streamlit": OUT_DIR / "fig_6_22_panel_streamlit.html",
    "browser": OUT_DIR / "fig_6_22_panel_browser.html",
}

UP = "#E5282E"
DOWN = "#1B6CE3"
GREEN = "#03C75A"
TEXT = "#1E1E23"
GRAY = "#8B8F96"
LINE = "#E5E8EB"


def fmt_원(n: float) -> str:
    return f"{n:,.0f}"


def fmt_손익(n: float) -> str:
    return f"{n:+,.0f}"


def 색(v: float) -> str:
    return UP if v > 0 else (DOWN if v < 0 else TEXT)


def 등락(v: float, 글: str) -> str:
    표시 = ("▲ " if v > 0 else "▼ " if v < 0 else "") + 글
    return f'<span style="color:{색(v)}">{표시}</span>'


CSS = f"""
* {{ box-sizing: border-box; }}
body {{
  margin: 0; padding: 24px 20px 36px; background: #EEF1F4;
  font-family: "Pretendard", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
  color: {TEXT};
}}
body.solo {{ padding: 16px; background: transparent; }}
.page-title {{
  text-align: center; font-size: 15px; color: #6B7280;
  margin: 0 0 16px; font-weight: 600;
}}
.page-title strong {{ color: {TEXT}; font-size: 18px; }}
.split {{
  display: grid; grid-template-columns: 1fr 1fr; gap: 16px;
  max-width: 1280px; margin: 0 auto; align-items: stretch;
}}
.col-label {{
  text-align: center; font-size: 12.5px; font-weight: 700; color: #4E5968;
  margin: 0 0 8px;
}}
.col-label span {{
  display: inline-block; padding: 3px 10px; border-radius: 999px;
  background: #fff; border: 1px solid #DDE1E6;
}}
.term {{
  background: #0C0C0C; color: #F3F3F3; border-radius: 10px; overflow: hidden;
  box-shadow: 0 10px 28px rgba(15,23,42,.16); border: 1px solid #2A2A2A;
  font-family: Consolas, "Cascadia Mono", "Courier New", monospace;
}}
.term-bar {{
  display: flex; align-items: center; gap: 7px;
  padding: 8px 12px; background: #1E1E1E; border-bottom: 1px solid #2E2E2E;
}}
.dot {{ width: 10px; height: 10px; border-radius: 50%; }}
.dot.r {{ background: #FF5F57; }} .dot.y {{ background: #FEBC2E; }} .dot.g {{ background: #28C840; }}
.term-title {{ margin-left: 6px; font-size: 12px; color: #B0B0B0;
               font-family: "Pretendard", sans-serif; }}
.term-body {{ padding: 12px 14px 16px; font-size: 12.5px; line-height: 1.55; min-height: 220px; }}
.ln .tm {{ color: #9CDCFE; }}
.ln .lv {{ color: #CE9178; }}
.ln.prompt {{ color: #DCDCAA; }}
.ln.out {{ color: #D4D4D4; }}
.cursor {{
  display: inline-block; width: 8px; height: 14px; background: #D4D4D4;
  margin-left: 2px; vertical-align: -2px;
}}
.right-stack {{ display: flex; flex-direction: column; gap: 12px; height: 100%; }}
.browser {{
  background: #fff; border-radius: 10px; overflow: hidden;
  border: 1px solid #D5DAE0; box-shadow: 0 8px 24px rgba(15,23,42,.10); flex: 1;
}}
.chrome {{
  display: flex; align-items: center; gap: 7px;
  padding: 7px 10px; background: #F3F4F6; border-bottom: 1px solid #E5E7EB;
}}
.url {{
  flex: 1; margin-left: 4px; background: #fff; border: 1px solid #E5E7EB;
  border-radius: 6px; padding: 3px 8px; font-size: 11px; color: #6B7280;
  font-family: "Pretendard", sans-serif;
}}
.mini {{ padding: 12px 14px 14px; }}
.nv-top {{ display: flex; align-items: center; gap: 7px; margin-bottom: 10px; }}
.nv-logo {{
  width: 22px; height: 22px; border-radius: 6px; background: {GREEN}; color: #fff;
  font-weight: 900; display: inline-flex; align-items: center; justify-content: center;
  font-size: 12px; font-family: "Pretendard", sans-serif;
}}
.nv-brand {{ font-size: 15px; font-weight: 800; letter-spacing: -0.03em; }}
.nv-pill {{
  display: inline-block; padding: 2px 7px; border-radius: 999px;
  font-size: 10.5px; font-weight: 700; background: #E8F8EF; color: #00A84E;
}}
.nv-time {{ margin-left: auto; color: {GRAY}; font-size: 11px; }}
.nv-sec {{
  font-size: 13px; font-weight: 800; margin: 0 0 8px; letter-spacing: -0.02em;
}}
.nv-sec small {{ font-size: 10.5px; font-weight: 500; color: {GRAY}; margin-left: 6px; }}
.tiles {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-bottom: 10px; }}
.tile {{
  border: 1px solid {LINE}; border-radius: 10px; padding: 8px 9px; background: #fff;
}}
.tile .l {{ font-size: 10.5px; color: #6B7280; font-weight: 600; }}
.tile .v {{ font-size: 13px; font-weight: 800; margin-top: 2px; letter-spacing: -0.02em; white-space: nowrap; }}
.tile .s {{ font-size: 10.5px; font-weight: 600; margin-top: 1px; }}
.nv-wrap {{ border: 1px solid {LINE}; border-radius: 10px; overflow: hidden; }}
table {{ width: 100%; border-collapse: collapse; font-size: 11.5px; }}
th {{
  background: #F7F8FA; color: #6B7280; font-weight: 600; font-size: 10.5px;
  text-align: right; padding: 6px 7px; border-bottom: 1px solid {LINE};
}}
th:first-child, td:first-child {{ text-align: left; }}
td {{
  text-align: right; padding: 6px 7px; border-bottom: 1px solid #F2F3F5;
  white-space: nowrap; font-variant-numeric: tabular-nums;
}}
.name {{ font-weight: 700; display: block; }}
.code {{ display: block; color: #A0A4AB; font-size: 10px; }}
.arrow {{
  text-align: center; margin: 10px 0 0; font-size: 12px; color: #6B7280; font-weight: 600;
}}
.arrow b {{ color: {GREEN}; }}
@media (max-width: 900px) {{ .split {{ grid-template-columns: 1fr; }} }}
"""


def parts(h: dict, now: datetime) -> dict[str, str]:
    원금 = h["평가금액"] - h["평가손익"]
    손익률 = h["평가손익"] / 원금 * 100 if 원금 > 0 else 0
    시각 = now.strftime("%Y.%m.%d %H:%M:%S")
    시각_짧 = now.strftime("%H:%M:%S")
    day = now.strftime("%Y-%m-%d")

    main_logs = [
        (f"{day} 08:55:12,041", "INFO", "토큰 발급 완료 (모의투자)"),
        (f"{day} 09:00:01,118", "INFO", "[눌림] 시작 — 종목 3개, 기준선 3개 준비"),
        (f"{day} 09:12:44,307", "INFO", "[매수 접수] 035420 2주 218,500원 주문번호 00001234"),
        (f"{day} 10:48:19,552", "INFO", "[매도 접수] 005930 4주 201,000원 주문번호 00001567"),
    ]
    main_html = "".join(
        f'<div class="ln"><span class="tm">{t}</span> <span class="lv">[{lv}]</span> {msg}</div>'
        for t, lv, msg in main_logs
    )
    st_html = "".join(
        f'<div class="ln {k}">{v if v else "&nbsp;"}</div>'
        for k, v in [
            ("prompt", "PS C:\\…\\trading&gt; streamlit run dashboard.py"),
            ("out", ""),
            ("out", "  You can now view your Streamlit app in your browser."),
            ("out", ""),
            ("out", "  Local URL: http://localhost:8501"),
            ("out", "  Network URL: http://192.168.0.12:8501"),
        ]
    )
    rows = ""
    for x in h["보유종목"][:2]:
        r = x["수익률"]
        rows += f"""
          <tr>
            <td><span class="name">{x['종목명']}</span><span class="code">{x['종목코드']}</span></td>
            <td class="num">{x['잔고수량']:,}</td>
            <td class="num" style="color:{색(r)};font-weight:700">{fmt_원(x['현재가'])}</td>
            <td class="num">{등락(r, f"{abs(r):.2f}%")}</td>
          </tr>"""

    main = f"""
      <div class="term" id="panel-main">
        <div class="term-bar">
          <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
          <span class="term-title">Windows PowerShell — trading</span>
        </div>
        <div class="term-body">
          <div class="ln prompt">PS C:\\…\\trading&gt; python main.py</div>
          {main_html}
          <div class="ln out">대기 중<span class="cursor"></span></div>
        </div>
      </div>"""

    streamlit = f"""
      <div class="term" id="panel-streamlit">
        <div class="term-bar">
          <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
          <span class="term-title">Windows PowerShell — trading</span>
        </div>
        <div class="term-body" style="min-height:0; padding-bottom:12px">
          {st_html}
        </div>
      </div>"""

    browser = f"""
      <div class="browser" id="panel-browser">
        <div class="chrome">
          <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
          <div class="url">localhost:8501 · 자동매매 시스템</div>
        </div>
        <div class="mini">
          <div class="nv-top">
            <span class="nv-logo">A</span>
            <span class="nv-brand">자동매매 시스템</span>
            <span class="nv-pill">모의투자</span>
            <span class="nv-time">{시각} 기준</span>
          </div>
          <div class="nv-sec">내 계좌<small>갱신 {시각_짧}</small></div>
          <div class="tiles">
            <div class="tile">
              <div class="l">추정순자산</div>
              <div class="v">{fmt_원(h['추정순자산'])}원</div>
            </div>
            <div class="tile">
              <div class="l">평가금액</div>
              <div class="v">{fmt_원(h['평가금액'])}원</div>
            </div>
            <div class="tile">
              <div class="l">평가손익</div>
              <div class="v" style="color:{색(h['평가손익'])}">{fmt_손익(h['평가손익'])}원</div>
              <div class="s">{등락(손익률, f"{abs(손익률):.2f}%")}</div>
            </div>
          </div>
          <div class="nv-sec">보유종목<small>{len(h['보유종목'])}종목</small></div>
          <div class="nv-wrap">
            <table>
              <thead><tr><th>종목명</th><th>수량</th><th>현재가</th><th>수익률</th></tr></thead>
              <tbody>{rows}</tbody>
            </table>
          </div>
        </div>
      </div>"""
    return {"main": main, "streamlit": streamlit, "browser": browser}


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


def build(h: dict, now: datetime) -> str:
    p = parts(h, now)
    body = f"""
  <p class="page-title"><strong>[그림 6-22] 시스템 실행 구조 — main.py + dashboard.py</strong><br/>
    터미널 두 개 · 왼쪽 전략 실행 · 오른쪽 대시보드</p>
  <div class="split">
    <div>
      <div class="col-label"><span>왼쪽 · python main.py</span></div>
      {p['main']}
    </div>
    <div>
      <div class="col-label"><span>오른쪽 · streamlit run dashboard.py</span></div>
      <div class="right-stack">
        {p['streamlit']}
        {p['browser']}
      </div>
    </div>
  </div>
  <p class="arrow">같은 <b>trading</b> 폴더 · main.py는 매매, dashboard.py는 감시·조작</p>
"""
    return wrap("그림 6-22 시스템 실행 구조", body)


def build_panels(h: dict, now: datetime) -> dict[str, str]:
    p = parts(h, now)
    return {
        "main": wrap("main.py 터미널", p["main"], solo=True),
        "streamlit": wrap("streamlit 터미널", p["streamlit"], solo=True),
        "browser": wrap("dashboard 브라우저", p["browser"], solo=True),
    }


def main() -> None:
    if OUT_JSON.exists() and "--fresh" not in sys.argv:
        h = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    else:
        h = get_holdings()
        if not h:
            raise SystemExit("잔고 조회 실패 — .env와 토큰을 확인하자.")
        OUT_JSON.write_text(json.dumps(h, ensure_ascii=False, indent=2), encoding="utf-8")
    now = datetime.now()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build(h, now), encoding="utf-8")
    for key, path in PANELS.items():
        path.write_text(build_panels(h, now)[key], encoding="utf-8")
        print(f"패널: {path}")
    print(f"HTML: {OUT_HTML}")
    print("캡처 PNG: fig_6_22_system.png / fig_6_22_panel_main.png / _streamlit.png / _browser.png")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()

