# 마법공식 스크리너 4단계 — 프롬프트와 실행 결과
# 실행: python _figures/fig_8_magic_steps.py
# 1·2단계는 스크립트 출력 그대로. 3단계 순위는 시총 상위 12종목으로 rank()를 확인한 결과.
# 4단계는 주문 함수를 호출하지 않고, 명단과 2026-11-25 종가만 보여 준다.
from __future__ import annotations

import html
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent / "out"
ROOT = Path(__file__).resolve().parent.parent / "ch07_strategies"

PROMPTS = {
    "step1": (
        "미국 상장 종목 중 시가총액 5억 달러 이상, 금융주·유틸리티·부동산 제외한 종목 리스트를 CSV로 뽑아줘. "
        "NYSE, NASDAQ, AMEX 모두 포함. 컬럼은 티커, 종목명, 섹터, 시가총액으로. "
        "yfinance나 finviz 같은 무료 소스에서 받아와도 되고, 유료 API 쓰면 어디 쓰는지 알려줘. "
        "파일명은 magic_universe.csv로 저장해줘."
    ),
    "step2": (
        "애플(AAPL)의 최근 3개년 손익계산서와 재무상태표에서 EBIT, 자본투하(Invested Capital), 순유형자산을 뽑아주는 함수 만들어줘. "
        "get_financials(티커) 형태로. 파일명은 get_financials.py로 저장해줘. "
        "yfinance로 시작해서 부족한 항목은 어떤 데이터가 필요한지 함께 알려줘."
    ),
    "step3": (
        "magic_universe.csv에서 티커를 하나씩 읽어서, get_financials(티커)로 재무를 받아 저장하는 코드 짜줘. "
        "종목당 1초 대기, 500종목마다 진행 상황 출력. 결과를 magic_financials.csv로 저장. "
        "이미 받은 종목은 건너뛰게 이어받기 기능도 넣어줘."
    ),
    "step3b": (
        "magic_financials.csv에서 두 가지 지표를 계산해줘. "
        "①ROIC = EBIT ÷ 자본투하. ②Earnings Yield(이익수익률) = EBIT ÷ (시가총액 + 순차입금). "
        "각각을 종목별로 순위 매기고, 두 순위의 합을 최종 순위로. "
        "결과를 magic_ranking.csv로 저장하고 상위 30개를 출력해줘."
    ),
    "step4": (
        "magic_ranking.csv의 상위 30개 종목을 균등 비중으로 매수하는 코드 짜줘. "
        "LS증권 REST API 사용. 이미 보유 중인 종목은 제외. "
        "파일명은 magic_buy.py로 저장해줘. 연 1회 실행."
    ),
}

# python get_financials.py 출력 (2026-11-27 실행)
STEP2 = """티커: AAPL
EBIT_2026: 158,063,000,000
EBIT_2025: 133,050,000,000
EBIT_2024: 123,216,000,000
EBIT: 158,063,000,000
투하자본_2026: 192,204,000,000
투하자본_2025: 172,390,000,000
투하자본_2024: 163,579,000,000
투하자본: 192,204,000,000
순유형자산_2026: 91,815,000,000
순유형자산_2025: 62,640,000,000
순유형자산_2024: 56,950,000,000
순유형자산: 91,815,000,000
시가총액: 5,167,353,167,872
순차입금: 37,756,997,632
부족한항목: 

눈으로 확인: EBIT이 손익계산서 영업이익과 맞는지, 투하자본이 상식적인지."""

# 시총 상위 12종목 get_financials → magic_rank.rank() (유효 10)
RANK_ROWS = [
    ("NVDA", "NVIDIA", 0.855, 0.040, 5),
    ("MSFT", "Microsoft", 0.350, 0.046, 7),
    ("GOOGL", "Alphabet", 0.346, 0.049, 7),
    ("META", "Meta Platforms", 0.316, 0.055, 7),
    ("AAPL", "Apple", 0.822, 0.030, 8),
    ("LLY", "Eli Lilly", 0.430, 0.023, 10),
    ("AMZN", "Amazon", 0.209, 0.035, 12),
    ("AVGO", "Broadcom", 0.177, 0.018, 16),
    ("TSLA", "Tesla", 0.062, 0.004, 18),
    ("SPCX", "SpaceX", -0.089, -0.001, 20),
]

# magic_ranking.csv 상위, yfinance 종가 2026-11-25. 주문은 호출하지 않음.
PRICES = [
    ("SNDK", 73.61, "Sandisk"),
    ("GEN", 30.17, "Gen Digital"),
    ("WDC", 272.45, "Western Digital"),
    ("ADBE", 232.83, "Adobe"),
    ("CI", 271.42, "Cigna"),
    ("INTU", 271.72, "Intuit"),
    ("GDDY", 105.14, "GoDaddy"),
    ("IT", 184.80, "Gartner"),
    ("DECK", 85.56, "Deckers"),
    ("MO", 76.28, "Altria"),
    ("BKNG", 149.50, "Booking"),
    ("FICO", 699.81, "Fair Isaac"),
    ("ACN", 240.49, "Accenture"),
    ("SOLV", 87.16, "Solventum"),
    ("SPG", 233.98, "Simon Property"),
    ("BR", 187.14, "Broadridge"),
    ("MU", 601.25, "Micron"),
    ("PTC", 196.00, "PTC"),
    ("HON", 225.10, "Honeywell"),
    ("EME", 628.72, "Emcor"),
]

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
  font-size: 13.5px; line-height: 1.45;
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
table.grid { width: 100%; border-collapse: collapse; margin-top: 8px; font-size: 13px; }
table.grid th { text-align: left; color: #9CA3AF; font-weight: 600; padding: 2px 10px 6px 0; }
table.grid td { padding: 2px 10px 2px 0; vertical-align: baseline; }
table.grid .num { text-align: right; font-variant-numeric: tabular-nums; }
table.grid tr.top td { background: rgba(3,199,90,.22); color: #E8FFE8; font-weight: 700; }
"""


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def line(text: str, *, hl: bool, highlight: bool, cls: str = "") -> str:
    body = esc(text)
    if highlight and hl:
        return f'<span class="hl">{body}</span>'
    if cls:
        return f'<span class="{cls}">{body}</span>'
    return body


def terminal(title: str, rows: list[tuple[str, bool, str]], *, highlight: bool, extra: str = "") -> str:
    body = "\n".join(
        f'<div class="row">{line(t, hl=h, highlight=highlight, cls=c)}</div>' if t else '<div class="row">&nbsp;</div>'
        for t, h, c in rows
    )
    return f"""
    <div class="term">
      <div class="term-bar">
        <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
        <span class="term-title">{esc(title)}</span>
      </div>
      <div class="term-body">{body}{extra}</div>
    </div>"""


def page(title: str, sub: str, prompt: str, term_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"/><title>{esc(title)}</title>
<style>{CSS}</style></head><body>
<p class="page-title"><strong>{esc(title)}</strong><br/>{esc(sub)}</p>
<div class="stack">
  <div class="card">
    <div class="kicker">프롬프트</div>
    <p class="quote">“{esc(prompt)}”</p>
  </div>
  {term_html}
</div>
</body></html>
"""


def universe_rows() -> list[tuple[str, bool, str]]:
    n = len(pd.read_csv(ROOT / "magic_universe.csv"))
    return [
        ("PS ch07_strategies> python us_universe.py", False, "ps"),
        (f"{n}종목 → magic_universe.csv", True, ""),
        ("", False, ""),
        ("PS ch07_strategies> 파일 앞부분", False, "ps"),
    ]


def universe_table() -> str:
    df = pd.read_csv(ROOT / "magic_universe.csv")
    body = ["<tr><th>티커</th><th>종목명</th><th>섹터</th><th class='num'>시가총액</th></tr>"]
    for rec in df.head(6).itertuples(index=False):
        name = str(rec.종목명)
        if len(name) > 42:
            name = name[:41] + "…"
        body.append(
            f"<tr><td>{esc(str(rec.티커))}</td><td>{esc(name)}</td><td>{esc(str(rec.섹터))}</td>"
            f"<td class='num'>{int(rec.시가총액):,}</td></tr>"
        )
    return "<table class='grid'>" + "".join(body) + "</table>"


def step2_rows() -> list[tuple[str, bool, str]]:
    rows = [("PS ch07_strategies> python get_financials.py", False, "ps")]
    for raw in STEP2.splitlines():
        hl = raw in ("EBIT: 158,063,000,000", "투하자본: 192,204,000,000", "순유형자산: 91,815,000,000")
        rows.append((raw, hl, ""))
    return rows


def step3_rows() -> list[tuple[str, bool, str]]:
    return [
        ("PS ch07_strategies> python magic_collect.py", False, "ps"),
        ("전체 2177 / 이미 받은 0 / 남은 2177", True, ""),
        ("", False, ""),
        ("# 종목당 1초. 500종목마다 진행이 찍힌다.", False, "muted"),
        ("# 끊기면 다시 실행할 때 받은 종목은 건너뛴다. 첫 줄 확인 후 멈춤.", False, "muted"),
    ]


def rank_rows() -> list[tuple[str, bool, str]]:
    return [
        ("PS ch07_strategies> 시총 상위 12종목만 rank() 확인", False, "ps"),
        ("유효 10종목. magic_ranking.csv 는 그대로 두었다.", False, "muted"),
    ]


def rank_table(*, highlight: bool) -> str:
    body = ["<tr><th>티커</th><th>종목명</th><th class='num'>ROIC</th><th class='num'>EarningYield</th><th class='num'>최종순위점수</th></tr>"]
    for i, (t, name, roic, ey, score) in enumerate(RANK_ROWS):
        cls = " class='top'" if highlight and i == 0 else ""
        body.append(
            f"<tr{cls}><td>{esc(t)}</td><td>{esc(name)}</td><td class='num'>{roic:.3f}</td>"
            f"<td class='num'>{ey:.3f}</td><td class='num'>{score}</td></tr>"
        )
    return "<table class='grid'>" + "".join(body) + "</table>"


def buy_rows() -> list[tuple[str, bool, str]]:
    rows = [
        ("PS ch07_strategies> 명단과 종가 확인 (주문 함수는 호출하지 않음)", False, "ps"),
        ("명단 20종목. 현재가 2026-11-25.", False, "muted"),
        ("", False, ""),
    ]
    for t, p, name in PRICES:
        rows.append((f"{t:6} ${p:8.2f}   {name}", False, ""))
    rows += [
        ("", False, ""),
        ("# 균등 비중. 이미 보유 중인 종목은 잔고를 본 뒤 뺀다.", False, "muted"),
        ("# 주문은 y를 입력한 뒤에만 나간다.", True, ""),
    ]
    return rows


PAGES = [
    ("fig_8_magic_step1", "1단계 — 전체 종목 리스트", "us_universe.py → magic_universe.csv", "step1", universe_rows, "ch07_strategies — us_universe.py"),
    ("fig_8_magic_step2", "2단계 — 한 종목의 3개년 재무", "get_financials.py · AAPL", "step2", step2_rows, "ch07_strategies — get_financials.py"),
    ("fig_8_magic_step3", "3단계 — 전체 종목 재무 수집", "magic_collect.py 첫 줄. 확인 후 멈춘 화면", "step3", step3_rows, "ch07_strategies — magic_collect.py"),
    ("fig_8_magic_step3_rank", "3단계 — 순위", "시총 상위 12종목으로 계산식 확인", "step3b", rank_rows, "ch07_strategies — magic_rank.py"),
    ("fig_8_magic_step4", "4단계 — 상위 종목 매수 전", "가격만 확인. 주문은 나가지 않은 화면", "step4", buy_rows, "ch07_strategies — magic_buy.py"),
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for stem, title, sub, key, rows_fn, term_title in PAGES:
        for highlight, suffix in ((True, ""), (False, "_plain")):
            extra = ""
            if stem == "fig_8_magic_step1":
                extra = universe_table()
            elif stem == "fig_8_magic_step3_rank":
                extra = rank_table(highlight=highlight)
            term = terminal(term_title, rows_fn(), highlight=highlight, extra=extra)
            html_doc = page(title, sub, PROMPTS[key], term)
            (OUT / f"{stem}{suffix}.html").write_text(html_doc, encoding="utf-8")
    print(f"HTML {len(PAGES) * 2}개 → {OUT}")


if __name__ == "__main__":
    main()
