# 거래대금 상위 — 프롬프트와 실행 결과
# 실행: python _figures/fig_8_3_volume.py
# trading/screen_result.csv(방금 돌린 LS t1463 결과)를 읽어 프롬프트+터미널 화면을 만든다.
# 프롬프트는 프롬프트모음.md 7장 절 01의 첫 번째 것. 날짜는 결과 파일이 저장된 날(데이터를 받은 날)이다.
from __future__ import annotations

import html
from datetime import date
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent / "out"
CSV = Path(__file__).resolve().parent.parent / "trading" / "screen_result.csv"
SHOW = 15

PROMPT = (
    "오늘 코스피·코스닥 전체 종목에서 거래대금 상위 100개 뽑고, "
    "거래대금 순위대로 정렬하고, 관리종목 제외하는 스크리닝 코드 짜줘. LS증권 API 써줘."
)

CSS = """
* { box-sizing: border-box; }
body {
  margin: 0; padding: 22px 18px 28px; background: #EEF1F4;
  font-family: "Pretendard", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
  color: #1E1E23;
}
.page-title {
  text-align: center; font-size: 14px; color: #6B7280;
  margin: 0 0 14px; font-weight: 600; line-height: 1.45;
}
.page-title strong { color: #1E1E23; font-size: 18px; font-weight: 800; }
.stack { max-width: 880px; margin: 0 auto; display: flex; flex-direction: column; gap: 12px; }
.card {
  background: #fff; border: 1px solid #D5DAE0; border-radius: 12px;
  box-shadow: 0 8px 24px rgba(15,23,42,.08); overflow: hidden;
}
.kicker {
  font-size: 12px; font-weight: 800; letter-spacing: 0.04em; color: #03C75A;
  padding: 10px 16px 0;
}
.quote {
  margin: 0; padding: 8px 16px 14px; font-size: 15px; line-height: 1.6;
  font-weight: 600; letter-spacing: -0.02em;
}
.term {
  background: #0C0C0C; color: #F3F3F3; border-radius: 12px; overflow: hidden;
  box-shadow: 0 10px 28px rgba(15,23,42,.16); border: 1px solid #2A2A2A;
  font-family: Consolas, "Cascadia Mono", "Courier New", monospace;
  font-size: 13px; line-height: 1.45;
}
.term-bar {
  display: flex; align-items: center; gap: 7px;
  padding: 8px 12px; background: #1E1E1E; border-bottom: 1px solid #2E2E2E;
}
.dot { width: 10px; height: 10px; border-radius: 50%; }
.dot.r { background: #FF5F57; } .dot.y { background: #FEBC2E; } .dot.g { background: #28C840; }
.term-title { margin-left: 6px; font-size: 12px; color: #B0B0B0; font-family: "Pretendard", "Malgun Gothic", sans-serif; }
.term-body { padding: 14px 16px 16px; }
.row { white-space: pre; }
.ps { color: #DCDCAA; }
.muted { color: #9CA3AF; }
.hl {
  display: inline-block; background: rgba(3,199,90,.22);
  outline: 2px solid #03C75A; border-radius: 3px; padding: 0 4px;
  color: #E8FFE8; font-weight: 700;
}
"""


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def line(text: str, *, hl: bool, highlight: bool, cls: str = "") -> str:
    body = esc(text) if text else "&nbsp;"
    if highlight and hl:
        return f'<span class="hl">{body}</span>'
    if cls:
        return f'<span class="{cls}">{body}</span>'
    return body


def terminal(rows: list[tuple[str, bool, str]], *, highlight: bool) -> str:
    body = "\n".join(
        f'<div class="row">{line(t, hl=h, highlight=highlight, cls=c)}</div>'
        for t, h, c in rows
    )
    return f"""
    <div class="term">
      <div class="term-bar">
        <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
        <span class="term-title">ch07_strategies — screen_volume_leaders.py</span>
      </div>
      <div class="term-body">{body}</div>
    </div>"""


def page(term_html: str) -> str:
    받은날 = date.fromtimestamp(CSV.stat().st_mtime).isoformat()
    return f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"/><title>거래대금 상위 스크리닝</title>
<style>{CSS}</style></head><body>
<p class="page-title"><strong>거래대금 상위</strong><br/>코스피·코스닥 전체 100종목 · 관리종목 제외 · 거래대금 순 · {받은날}</p>
<div class="stack">
  <div class="card">
    <div class="kicker">프롬프트</div>
    <p class="quote">“{esc(PROMPT)}”</p>
  </div>
  {term_html}
</div>
</body></html>
"""


def rows() -> list[tuple[str, bool, str]]:
    df = pd.read_csv(CSV, dtype={"종목코드": str})
    shown = df.head(SHOW)
    lines = shown.to_string(index=False).splitlines()
    out: list[tuple[str, bool, str]] = [
        ("PS ch07_strategies> python screen_volume_leaders.py 전체", False, "ps"),
        ("", False, ""),
    ]
    for i, text in enumerate(lines):
        out.append((text, i == 1, ""))  # 거래대금 1위 행
    out += [
        ("", False, ""),
        (f"… 상위 {SHOW}행. 파일에는 {len(df)}종목.", False, "muted"),
        (f"{len(df)}종목 → trading/screen_result.csv", True, ""),
    ]
    return out


def shoot(html_path: Path, png_path: Path) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 960, "height": 720})
        page.goto(html_path.resolve().as_uri())
        page.screenshot(path=str(png_path), full_page=True)
        browser.close()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    made = []
    for highlight, suffix in ((True, ""), (False, "_plain")):
        html_path = OUT / f"fig_8_3_volume{suffix}.html"
        png_path = OUT / f"fig_8_3_volume{suffix}.png"
        html_path.write_text(page(terminal(rows(), highlight=highlight)), encoding="utf-8")
        shoot(html_path, png_path)
        made.append(png_path.name)
    print("저장:", ", ".join(made))


if __name__ == "__main__":
    main()
