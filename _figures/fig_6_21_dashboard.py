# [그림 6-21] 대시보드 바꾸기 전과 후
# 실행: python _figures/fig_6_21_dashboard.py
# 모의투자 잔고를 읽어 기본 Streamlit / 네이버페이 증권 스타일 / 스마트폰을
# 한 장 HTML로 만들고, 브라우저로 열어 캡처한다.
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
OUT_HTML = OUT_DIR / "fig_6_21_dashboard.html"
OUT_JSON = OUT_DIR / "fig_6_21_data.json"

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


def build(h: dict, now: datetime) -> str:
    원금 = h["평가금액"] - h["평가손익"]
    손익률 = h["평가손익"] / 원금 * 100 if 원금 > 0 else 0
    시각 = now.strftime("%Y.%m.%d %H:%M:%S")
    시각_짧 = now.strftime("%H:%M:%S")

    보유 = h["보유종목"]
    before_rows = ""
    after_rows = ""
    phone_rows = ""
    for x in 보유:
        r = x["수익률"]
        before_rows += f"""
          <tr>
            <td>{x['종목명']}</td><td>{x['종목코드']}</td>
            <td class="num">{x['잔고수량']:,}</td>
            <td class="num">{fmt_원(x['평균단가'])}</td>
            <td class="num">{fmt_원(x['현재가'])}</td>
            <td class="num">{r:.2f}</td>
          </tr>"""
        after_rows += f"""
          <tr>
            <td><span class="name">{x['종목명']}</span><span class="code">{x['종목코드']}</span></td>
            <td class="num">{x['잔고수량']:,}</td>
            <td class="num">{fmt_원(x['평균단가'])}</td>
            <td class="num" style="color:{색(r)};font-weight:700">{fmt_원(x['현재가'])}</td>
            <td class="num" style="color:{색(r)}">{fmt_손익(x['평가손익'])}</td>
            <td class="num">{등락(r, f"{abs(r):.2f}%")}</td>
          </tr>"""
        phone_rows += f"""
          <div class="ph-row">
            <div>
              <div class="name">{x['종목명']}</div>
              <div class="code">{x['종목코드']} · {x['잔고수량']:,}주</div>
            </div>
            <div class="rt">
              <div style="color:{색(r)};font-weight:700">{fmt_원(x['현재가'])}</div>
              <div>{등락(r, f"{abs(r):.2f}%")}</div>
            </div>
          </div>"""

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<title>그림 6-21 대시보드 바꾸기 전과 후</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css"/>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 28px 24px 40px;
    background: #EEF1F4;
    font-family: "Pretendard", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
    color: {TEXT};
  }}
  .page-title {{
    text-align: center; font-size: 15px; color: #6B7280;
    margin: 0 0 18px; font-weight: 600; letter-spacing: -0.02em;
  }}
  .page-title strong {{ color: {TEXT}; font-size: 18px; }}
  .grid {{
    display: grid;
    grid-template-columns: 1fr 1fr 320px;
    gap: 18px;
    align-items: start;
    max-width: 1480px;
    margin: 0 auto;
  }}
  .label {{
    text-align: center; font-size: 13px; font-weight: 700;
    color: #4E5968; margin: 0 0 8px;
  }}
  .label span {{
    display: inline-block; padding: 3px 10px; border-radius: 999px;
    background: #fff; border: 1px solid #DDE1E6;
  }}

  /* ── 공통 브라우저 창 ── */
  .win {{
    background: #fff; border-radius: 12px; overflow: hidden;
    box-shadow: 0 8px 28px rgba(15, 23, 42, 0.10);
    border: 1px solid #D5DAE0;
  }}
  .chrome {{
    display: flex; align-items: center; gap: 8px;
    padding: 8px 12px; background: #F3F4F6; border-bottom: 1px solid #E5E7EB;
  }}
  .dot {{ width: 10px; height: 10px; border-radius: 50%; }}
  .dot.r {{ background: #FF5F57; }} .dot.y {{ background: #FEBC2E; }} .dot.g {{ background: #28C840; }}
  .url {{
    flex: 1; margin-left: 6px; background: #fff; border: 1px solid #E5E7EB;
    border-radius: 6px; padding: 4px 10px; font-size: 11px; color: #6B7280;
  }}
  .app {{ display: flex; min-height: 560px; }}
  .side {{
    width: 168px; flex-shrink: 0; padding: 14px 10px;
    border-right: 1px solid #EEF0F2; font-size: 13px;
  }}
  .side .nav {{ padding: 7px 10px; border-radius: 8px; margin: 2px 0; color: #4E5968; }}
  .main {{ flex: 1; padding: 16px 18px 20px; overflow: hidden; }}

  /* ── Before: 기본 Streamlit ── */
  .before .side {{ background: #F0F2F6; }}
  .before .nav.active {{ background: rgba(255,75,75,.12); color: #FF4B4B; font-weight: 700; }}
  .before h1 {{
    margin: 0 0 4px; font-size: 1.75rem; font-weight: 600;
    font-family: "Source Sans Pro", "Pretendard", sans-serif;
  }}
  .before .caption {{ color: #808495; font-size: 12.5px; margin-bottom: 14px; }}
  .before .btns {{ display: flex; gap: 8px; margin-bottom: 16px; }}
  .before .btn {{
    border: none; border-radius: 4px; padding: 6px 14px; font-size: 13px; font-weight: 600;
  }}
  .before .btn.pri {{ background: #FF4B4B; color: #fff; }}
  .before .btn.sec {{ background: #fff; color: #31333F; border: 1px solid #D6D6D9; }}
  .before .status {{ font-size: 13px; margin-bottom: 18px; color: #31333F; }}
  .before h3 {{ margin: 0 0 10px; font-size: 1.05rem; font-weight: 600; }}
  .metrics {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 18px; }}
  .metric .lab {{ font-size: 12.5px; color: #808495; }}
  .metric .val {{ font-size: 1.55rem; font-weight: 600; color: #31333F; letter-spacing: -0.02em; margin-top: 2px; }}
  .metric .delta {{ font-size: 12px; color: #808495; margin-top: 2px; }}
  .st-table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
  .st-table th {{
    text-align: left; padding: 8px 8px; border-bottom: 1px solid #E6EAF1;
    color: #31333F; font-weight: 600; background: #fff; white-space: nowrap;
  }}
  .st-table td {{
    padding: 7px 8px; border-bottom: 1px solid #F0F2F6; color: #31333F; white-space: nowrap;
  }}
  .st-table .num {{ text-align: right; font-variant-numeric: tabular-nums; }}

  /* ── After: 네이버페이 증권 스타일 ── */
  .after .side {{ background: #fff; }}
  .after .nav.active {{ background: #E8F8EF; color: {GREEN}; font-weight: 700; }}
  .nv-top {{ display: flex; align-items: center; gap: 8px; margin: 0 0 10px; }}
  .nv-logo {{
    width: 28px; height: 28px; border-radius: 8px; background: {GREEN}; color: #fff;
    font-weight: 900; display: inline-flex; align-items: center; justify-content: center; font-size: 14px;
  }}
  .nv-brand {{ font-size: 20px; font-weight: 800; letter-spacing: -0.04em; }}
  .nv-pill {{
    display: inline-block; padding: 2px 8px; border-radius: 999px;
    font-size: 11px; font-weight: 700; background: #E8F8EF; color: #00A84E;
  }}
  .nv-time {{ margin-left: auto; color: {GRAY}; font-size: 12px; }}
  .nv-sec {{
    display: flex; align-items: baseline; gap: 8px; font-size: 16px; font-weight: 800;
    letter-spacing: -0.03em; margin: 4px 0 10px;
  }}
  .nv-sec small {{ font-size: 11.5px; font-weight: 500; color: {GRAY}; }}
  .tiles {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 14px; }}
  .tile {{
    border: 1px solid {LINE}; border-radius: 12px; padding: 10px 12px; background: #fff;
  }}
  .tile.hl {{ box-shadow: 0 0 0 2px rgba(3,199,90,.22); }}
  .tile .l {{ font-size: 11.5px; color: #6B7280; font-weight: 600; }}
  .tile .v {{ font-size: 16px; font-weight: 800; letter-spacing: -0.03em; margin-top: 3px; white-space: nowrap; }}
  .tile .s {{ font-size: 11.5px; font-weight: 600; margin-top: 2px; }}
  .nv-wrap {{ border: 1px solid {LINE}; border-radius: 12px; overflow: hidden; }}
  .nv-table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
  .nv-table th {{
    background: #F7F8FA; color: #6B7280; font-weight: 600; font-size: 11.5px;
    text-align: right; padding: 8px 8px; border-bottom: 1px solid {LINE}; white-space: nowrap;
  }}
  .nv-table th:first-child, .nv-table td:first-child {{ text-align: left; }}
  .nv-table td {{
    text-align: right; padding: 8px 8px; border-bottom: 1px solid #F2F3F5;
    white-space: nowrap; font-variant-numeric: tabular-nums;
  }}
  .nv-table .name {{ font-weight: 700; display: block; }}
  .nv-table .code {{ display: block; color: #A0A4AB; font-size: 11px; }}
  /* ── Phone ── */
  .phone-wrap {{ display: flex; flex-direction: column; align-items: center; }}
  .phone {{
    width: 300px; border-radius: 36px; background: #111;
    padding: 12px 10px 18px; box-shadow: 0 12px 36px rgba(15,23,42,.18);
  }}
  .notch {{
    width: 96px; height: 10px; background: #222; border-radius: 0 0 10px 10px;
    margin: 0 auto 8px;
  }}
  .ph-screen {{
    background: #fff; border-radius: 24px; overflow: hidden; min-height: 520px;
    padding: 14px 12px 16px;
  }}
  .ph-top {{ display: flex; align-items: center; gap: 6px; margin-bottom: 12px; }}
  .ph-top .nv-brand {{ font-size: 16px; }}
  .ph-tiles {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 12px; }}
  .ph-tiles .tile .v {{ font-size: 14px; }}
  .ph-row {{
    display: flex; justify-content: space-between; align-items: center;
    padding: 10px 2px; border-bottom: 1px solid #F2F3F5; font-size: 13px;
  }}
  .ph-row .name {{ font-weight: 700; }}
  .ph-row .code {{ color: {GRAY}; font-size: 11px; }}
  .ph-row .rt {{ text-align: right; }}

  @media (max-width: 1200px) {{
    .grid {{ grid-template-columns: 1fr 1fr; }}
    .phone-wrap {{ grid-column: 1 / -1; }}
  }}
</style>
</head>
<body>
  <p class="page-title"><strong>[그림 6-21] 대시보드 바꾸기 전과 후</strong><br/>
    같은 첫 화면 · 왼쪽 기본 Streamlit · 오른쪽·스마트폰 참고 화면 스타일</p>

  <div class="grid">
    <!-- BEFORE -->
    <div>
      <div class="label"><span>바꾸기 전 · 기본 Streamlit</span></div>
      <div class="win before">
        <div class="chrome">
          <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
          <div class="url">localhost:8501 · 자동매매 시스템</div>
        </div>
        <div class="app">
          <aside class="side">
            <div class="nav active">홈</div>
            <div class="nav">스크리닝</div>
            <div class="nav">시세</div>
            <div class="nav">전략설정</div>
          </aside>
          <div class="main">
            <h1>자동매매 시스템</h1>
            <div class="caption">모의투자 · {시각} 기준</div>
            <div class="btns">
              <button class="btn pri">매매 시작</button>
              <button class="btn sec">매매 중지</button>
            </div>
            <div class="status">상태: 정지</div>
            <h3>잔고</h3>
            <div class="metrics">
              <div class="metric">
                <div class="lab">추정순자산</div>
                <div class="val">{fmt_원(h['추정순자산'])}</div>
              </div>
              <div class="metric">
                <div class="lab">평가금액</div>
                <div class="val">{fmt_원(h['평가금액'])}</div>
              </div>
              <div class="metric">
                <div class="lab">평가손익</div>
                <div class="val">{fmt_손익(h['평가손익'])}</div>
                <div class="delta">{손익률:+.2f}%</div>
              </div>
            </div>
            <h3>보유종목</h3>
            <table class="st-table">
              <thead>
                <tr><th>종목명</th><th>종목코드</th><th class="num">잔고수량</th>
                    <th class="num">평균단가</th><th class="num">현재가</th><th class="num">수익률</th></tr>
              </thead>
              <tbody>{before_rows}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- AFTER -->
    <div>
      <div class="label"><span>바꾸기 후 · 참고 화면 스타일</span></div>
      <div class="win after">
        <div class="chrome">
          <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
          <div class="url">localhost:8501 · 자동매매 시스템</div>
        </div>
        <div class="app">
          <aside class="side">
            <div class="nav active">홈</div>
            <div class="nav">스크리닝</div>
            <div class="nav">시세</div>
            <div class="nav">전략설정</div>
          </aside>
          <div class="main">
            <div class="nv-top">
              <span class="nv-logo">A</span>
              <span class="nv-brand">자동매매 시스템</span>
              <span class="nv-pill">모의투자</span>
              <span class="nv-time">{시각} 기준</span>
            </div>
            <div class="nv-sec">내 계좌<small>갱신 {시각_짧} · 30초마다</small></div>
            <div class="tiles">
              <div class="tile hl">
                <div class="l">추정순자산</div>
                <div class="v">{fmt_원(h['추정순자산'])}원</div>
              </div>
              <div class="tile">
                <div class="l">평가금액</div>
                <div class="v">{fmt_원(h['평가금액'])}원</div>
              </div>
              <div class="tile hl">
                <div class="l">평가손익</div>
                <div class="v" style="color:{색(h['평가손익'])}">{fmt_손익(h['평가손익'])}원</div>
                <div class="s">{등락(손익률, f"{abs(손익률):.2f}%")}</div>
              </div>
            </div>
            <div class="nv-sec">보유종목<small>{len(보유)}종목</small></div>
            <div class="nv-wrap">
              <table class="nv-table">
                <thead>
                  <tr><th>종목명</th><th>잔고수량</th><th>평균단가</th>
                      <th>현재가</th><th>평가손익</th><th>수익률</th></tr>
                </thead>
                <tbody>{after_rows}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- PHONE -->
    <div class="phone-wrap">
      <div class="label"><span>스마트폰 · 같은 스타일</span></div>
      <div class="phone">
        <div class="notch"></div>
        <div class="ph-screen">
          <div class="ph-top">
            <span class="nv-logo" style="width:24px;height:24px;font-size:12px">A</span>
            <span class="nv-brand">자동매매 시스템</span>
            <span class="nv-pill">모의</span>
          </div>
          <div class="nv-sec" style="font-size:14px">내 계좌<small>{시각_짧}</small></div>
          <div class="ph-tiles">
            <div class="tile hl">
              <div class="l">추정순자산</div>
              <div class="v">{fmt_원(h['추정순자산'])}</div>
            </div>
            <div class="tile hl">
              <div class="l">평가손익</div>
              <div class="v" style="color:{색(h['평가손익'])}">{fmt_손익(h['평가손익'])}</div>
              <div class="s">{등락(손익률, f"{abs(손익률):.2f}%")}</div>
            </div>
          </div>
          <div class="nv-sec" style="font-size:14px">보유종목<small>{len(보유)}</small></div>
          {phone_rows}
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""


def main() -> None:
    h = get_holdings()
    if not h:
        raise SystemExit("잔고 조회 실패 — .env와 토큰을 확인하자.")
    now = datetime.now()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(h, ensure_ascii=False, indent=2), encoding="utf-8")
    OUT_HTML.write_text(build(h, now), encoding="utf-8")
    print(f"HTML: {OUT_HTML}")
    print(f"데이터: {OUT_JSON}")
    print("캡처: 브라우저에서 HTML을 열고 _figures/out/fig_6_21_dashboard.png 로 저장")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
