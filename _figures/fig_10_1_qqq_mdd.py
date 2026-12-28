# [그림 10-1] QQQ 장기 차트 — 20년+ + MDD 표시
# 실행: python _figures/fig_10_1_qqq_mdd.py
# QQQ 월봉 20년 이상. 2000 닷컴 · 2008 금융위기 · 2022 하락 구간에 MDD(-80%, -52%, -35%) 음영.
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib import font_manager, rcParams
import pandas as pd
import yfinance as yf

# 한글 라벨
for _name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if any(f.name == _name for f in font_manager.fontManager.ttflist):
        rcParams["font.family"] = _name
        break
rcParams["axes.unicode_minus"] = False

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_PNG = OUT_DIR / "fig_10_1_qqq_mdd.png"
OUT_PLAIN = OUT_DIR / "fig_10_1_qqq_mdd_plain.png"
OUT_CSV = OUT_DIR / "fig_10_1_qqq_monthly.csv"

# 책 표기 MDD. 구간은 고점→저점(월말 기준에 가깝게).
MDD_ZONES = [
    # label, start, end, mdd_text, face color
    ("닷컴버블", "2000-03-01", "2002-10-31", "MDD -80%", "#F8C4C4"),
    ("금융위기", "2007-10-01", "2009-02-28", "MDD -52%", "#F5D9A8"),
    ("2022 하락", "2021-11-01", "2022-12-31", "MDD -35%", "#C9DDF8"),
]

GREEN = "#03C75A"
TEXT = "#1E1E23"
GRAY = "#6B7280"
LINE = "#1E1E23"


def load_monthly() -> pd.Series:
    """QQQ 월말 종가 (가능하면 1999~)."""
    df = yf.download("QQQ", start="1999-03-01", progress=False, auto_adjust=True)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    close = df["Close"].dropna()
    monthly = close.resample("ME").last().dropna()
    return monthly


def plot(series: pd.Series, *, highlight: bool = True) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(11.2, 5.6), dpi=160)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FAFBFC")

    ax.plot(series.index, series.values, color=LINE, linewidth=1.6, label="QQQ 월말 종가")
    ax.fill_between(series.index, series.values, color=GREEN, alpha=0.08)

    ymin, ymax = float(series.min()) * 0.85, float(series.max()) * 1.08
    ax.set_ylim(ymin, ymax)

    for name, start, end, mdd, face in MDD_ZONES:
        s, e = pd.Timestamp(start), pd.Timestamp(end)
        alpha = 0.55 if highlight else 0.35
        edge = dict(edgecolor="#E5282E", linewidth=1.4) if highlight and "80%" in mdd else {}
        ax.axvspan(s, e, facecolor=face, alpha=alpha, zorder=0, **edge)
        # 라벨 위치: 구간 중앙, 위쪽
        mid = s + (e - s) / 2
        y = ymax - (ymax - ymin) * (0.08 if "80%" in mdd else 0.18 if "52%" in mdd else 0.12)
        weight = "bold" if highlight else "normal"
        ax.text(
            mid, y, f"{name}\n{mdd}",
            ha="center", va="top", fontsize=9.5, fontweight=weight, color="#7A1F1F" if "80%" in mdd else "#3B4A5C",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none", alpha=0.82),
        )

    ax.set_title("QQQ 장기 차트 (월봉) — 20년+ · 주요 MDD", fontsize=14, fontweight="bold",
                 color=TEXT, pad=12, loc="left")
    ax.set_ylabel("종가 (USD)", fontsize=10, color=GRAY)
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.tick_params(axis="both", labelsize=9, colors=GRAY)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.spines["left"].set_color("#D5DAE0")
    ax.spines["bottom"].set_color("#D5DAE0")
    ax.grid(axis="y", color="#EEF0F2", linewidth=0.8)
    ax.legend(loc="upper left", frameon=False, fontsize=9)

    caption = "[그림 10-1] 닷컴 -80% · 금융위기 -52% · 2022 -35% 구간에 음영"
    fig.text(0.01, 0.01, caption, fontsize=8.5, color=GRAY)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    return fig


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    monthly = load_monthly()
    monthly.to_csv(OUT_CSV, header=["Close"])
    print(f"월봉 {len(monthly)}개 · {monthly.index[0]:%Y-%m} ~ {monthly.index[-1]:%Y-%m}")

    fig = plot(monthly, highlight=True)
    fig.savefig(OUT_PNG, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    fig2 = plot(monthly, highlight=False)
    fig2.savefig(OUT_PLAIN, bbox_inches="tight", facecolor="white")
    plt.close(fig2)

    print(f"강조: {OUT_PNG}")
    print(f"원본: {OUT_PLAIN}")
    if "--show" in sys.argv:
        plot(monthly, highlight=True)
        plt.show()


if __name__ == "__main__":
    main()
