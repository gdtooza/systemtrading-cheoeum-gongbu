# [그림 8-7] OpenDART로 받은 삼성전자 3개년 재무
# 실행: python _figures/fig_8_7_opendart.py
# 왼쪽: 터미널(매출·영업이익·순이익·자본총계 3개년). 오른쪽: DART 사업보고서 같은 숫자.
# 숫자: dart_financials.get_3years("005930") 실호출(백만원). --offline 이면 캐시/폴백.
from __future__ import annotations

import json
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_8_7_opendart.html"
OUT_PLAIN = OUT_DIR / "fig_8_7_opendart_plain.html"
OUT_JSON = OUT_DIR / "fig_8_7_live.json"

# 폴백(오프라인) — 이전 공시값
YEAR = 2024
ROWS = [
    ("매출액", 302_231_360, 258_935_494, 300_870_903),
    ("영업이익", 43_376_630, 6_566_976, 32_725_961),
    ("당기순이익", 55_654_077, 15_487_100, 34_451_351),
    ("자본총계", 354_749_604, 363_677_865, 402_192_070),
]
HL_NAME = "매출액"
SOURCE = "폴백(하드코딩)"


def load_live() -> None:
    """OpenDART 실호출 → YEAR/ROWS 갱신."""
    global YEAR, ROWS, SOURCE
    sys.path.insert(0, str(ROOT / "ch07_strategies"))
    from dart_financials import get_3years  # noqa: WPS433

    d = get_3years("005930")
    if not d:
        raise RuntimeError("OpenDART에서 재무를 못 받았다.")
    YEAR = int(d["기준연도"])
    rows = []
    for name in ("매출액", "영업이익", "당기순이익", "자본총계"):
        vals = d.get(name)
        if not vals or any(v is None for v in vals):
            raise RuntimeError(f"{name} 값이 비었다: {vals}")
        # 원 → 백만원
        rows.append((name, int(round(vals[0] / 1e6)), int(round(vals[1] / 1e6)), int(round(vals[2] / 1e6))))
    ROWS = rows
    SOURCE = f"OpenDART 실호출 · {d.get('재무구분', 'CFS')}"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(
        json.dumps({"기준연도": YEAR, "재무구분": d.get("재무구분"), "rows": ROWS, "source": SOURCE},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

CSS = """
* { box-sizing: border-box; }
body {
  margin: 0; padding: 24px 20px 32px; background: #EEF1F4;
  font-family: "Pretendard", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
  color: #1E1E23;
}
body.solo { padding: 16px; background: transparent; }
.page-title {
  text-align: center; font-size: 15px; color: #6B7280;
  margin: 0 0 16px; font-weight: 600;
}
.page-title strong { color: #1E1E23; font-size: 18px; }
.split {
  display: grid; grid-template-columns: 1fr 1fr; gap: 16px;
  max-width: 1180px; margin: 0 auto; align-items: start;
}
.label {
  text-align: center; font-size: 12.5px; font-weight: 700; color: #4E5968; margin: 0 0 8px;
}
.label span {
  display: inline-block; padding: 3px 10px; border-radius: 999px;
  background: #fff; border: 1px solid #DDE1E6;
}
.term {
  background: #0C0C0C; color: #F3F3F3; border-radius: 10px; overflow: hidden;
  box-shadow: 0 10px 28px rgba(15,23,42,.16); border: 1px solid #2A2A2A;
  font-family: Consolas, "Cascadia Mono", "Courier New", monospace;
  font-size: 12.5px; line-height: 1.5;
}
.term-bar {
  display: flex; align-items: center; gap: 7px;
  padding: 8px 12px; background: #1E1E1E; border-bottom: 1px solid #2E2E2E;
}
.dot { width: 10px; height: 10px; border-radius: 50%; }
.dot.r { background: #FF5F57; } .dot.y { background: #FEBC2E; } .dot.g { background: #28C840; }
.term-title { margin-left: 6px; font-size: 12px; color: #B0B0B0; font-family: "Pretendard", sans-serif; }
.term-body { padding: 12px 14px 16px; white-space: pre; overflow-x: auto; }
.prompt { color: #DCDCAA; }
.hl {
  background: rgba(3,199,90,.22); outline: 2px solid #03C75A; border-radius: 3px;
  color: #E8FFE8; font-weight: 700; padding: 0 3px;
}
.browser {
  background: #fff; border-radius: 10px; overflow: hidden;
  border: 1px solid #D5DAE0; box-shadow: 0 8px 24px rgba(15,23,42,.10);
}
.chrome {
  display: flex; align-items: center; gap: 7px;
  padding: 7px 10px; background: #F3F4F6; border-bottom: 1px solid #E5E7EB;
}
.url {
  flex: 1; margin-left: 4px; background: #fff; border: 1px solid #E5E7EB;
  border-radius: 6px; padding: 3px 8px; font-size: 11px; color: #6B7280;
  font-family: "Pretendard", sans-serif;
}
.dart {
  padding: 14px 16px 18px; font-family: "Pretendard", "Malgun Gothic", sans-serif;
}
.dart h2 { margin: 0 0 4px; font-size: 16px; font-weight: 800; }
.dart .sub { color: #8B8F96; font-size: 12px; margin-bottom: 12px; }
.dart table { width: 100%; border-collapse: collapse; font-size: 13px; }
.dart th {
  background: #1B3A5F; color: #fff; font-weight: 600; font-size: 12px;
  padding: 8px 10px; text-align: right;
}
.dart th:first-child { text-align: left; }
.dart td {
  padding: 8px 10px; border-bottom: 1px solid #E5E8EB; text-align: right;
  font-variant-numeric: tabular-nums;
}
.dart td:first-child { text-align: left; font-weight: 700; }
.dart tr:nth-child(even) td { background: #F7F9FC; }
.dart td.hl, .dart .cell-hl {
  background: rgba(3,199,90,.18) !important;
  outline: 2px solid #03C75A; font-weight: 800; color: #0B6B3A;
}
.note {
  text-align: center; font-size: 12px; color: #6B7280; margin-top: 12px; font-weight: 600;
}
@media (max-width: 900px) { .split { grid-template-columns: 1fr; } }
"""


def fmt(n: int) -> str:
    return f"{n:,}"


def terminal_text(*, highlight: bool) -> str:
    lines = [
        f'<span class="prompt">PS C:\\…\\ch07_strategies&gt;</span> python dart_financials.py',
        f"삼성전자 005930 · CFS · 기준연도 {YEAR} (전전기 {YEAR-2} / 전기 {YEAR-1} / 당기 {YEAR})",
        f"{'계정':8} {'전전기':>16} {'전기':>16} {'당기':>16}   (백만원)",
    ]
    for name, a, b, c in ROWS:
        ca, cb, cc = fmt(a), fmt(b), fmt(c)
        if highlight and name == HL_NAME:
            cc = f'<span class="hl">{cc}</span>'
        # pad account name in monospace-ish width
        lines.append(f"{name:<8} {ca:>16} {cb:>16} {cc:>16}")
    return "\n".join(lines)


def dart_table(*, highlight: bool) -> str:
    # 삼성전자 제기: 제56기=2024 → 제기 = 연도 - 1968
    g = YEAR - 1968
    head = f"""
      <tr>
        <th>과목</th>
        <th>제 {g-2} 기<br/>(전전기 {YEAR-2})</th>
        <th>제 {g-1} 기<br/>(전기 {YEAR-1})</th>
        <th>제 {g} 기<br/>(당기 {YEAR})</th>
      </tr>"""
    body = []
    for name, a, b, c in ROWS:
        if highlight and name == HL_NAME:
            body.append(
                f"<tr><td>{name}</td><td>{fmt(a)}</td><td>{fmt(b)}</td>"
                f'<td class="hl">{fmt(c)}</td></tr>'
            )
        else:
            body.append(f"<tr><td>{name}</td><td>{fmt(a)}</td><td>{fmt(b)}</td><td>{fmt(c)}</td></tr>")
    return f"<table><thead>{head}</thead><tbody>{''.join(body)}</tbody></table>"


def panel(*, highlight: bool = True) -> str:
    return f"""
  <div class="split" id="panel-opendart">
    <div>
      <div class="label"><span>왼쪽 · OpenDART 터미널</span></div>
      <div class="term">
        <div class="term-bar">
          <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
          <span class="term-title">Windows PowerShell — ch07_strategies</span>
        </div>
        <div class="term-body">{terminal_text(highlight=highlight)}</div>
      </div>
    </div>
    <div>
      <div class="label"><span>오른쪽 · DART 사업보고서</span></div>
      <div class="browser">
        <div class="chrome">
          <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
          <div class="url">dart.fss.or.kr · 삼성전자 사업보고서 · 연결재무제표</div>
        </div>
        <div class="dart">
          <h2>연결 요약 재무현황</h2>
          <div class="sub">삼성전자주식회사와 그 종속기업 · 단위: 백만원 · CFS</div>
          {dart_table(highlight=highlight)}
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
  <p class="page-title"><strong>[그림 8-7] OpenDART로 받은 삼성전자 3개년 재무</strong><br/>
    터미널 출력 ↔ DART 사업보고서 · 같은 숫자</p>
  {panel(highlight=highlight)}
"""
    return wrap("그림 8-7 OpenDART 삼성전자 재무", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if "--offline" not in sys.argv:
        load_live()
        print(f"출처: {SOURCE} · 기준연도 {YEAR}")
        for name, a, b, c in ROWS:
            print(f"  {name}: {a:,} / {b:,} / {c:,}")
    else:
        print(f"출처: {SOURCE} (--offline)")
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    OUT_PLAIN.write_text(build(highlight=False), encoding="utf-8")
    (OUT_DIR / "fig_8_7_panel_opendart.html").write_text(
        wrap("OpenDART 재무", panel(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_8_7_panel_opendart_plain.html").write_text(
        wrap("OpenDART 재무(원본)", panel(highlight=False), solo=True), encoding="utf-8"
    )
    print(f"HTML: {OUT_HTML}")
    print(f"원본: {OUT_PLAIN}")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
