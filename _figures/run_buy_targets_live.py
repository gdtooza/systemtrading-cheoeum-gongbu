# 실호출로 buy_targets.csv + fig_8_4용 JSON 생성
import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "trading"))
from get_price import get_daily, get_quote  # noqa: E402
from strategy_pullback import load_watchlist, 기준_이름, 끝난_날만, 매수_기준선, 빈칸  # noqa: E402

엔벨롭 = 0.20
wl = load_watchlist()
OUT_CSV = ROOT / "trading" / "buy_targets.csv"
OUT_JSON = ROOT / "_figures" / "out" / "fig_8_4_live.json"


def 지표(close: pd.Series) -> dict:
    ma7, ma15, ma20 = (close.tail(n).mean() for n in (7, 15, 20))
    return {"7일선": ma7, "15일선": ma15, "20일선": ma20, "엔벨롭하단": ma20 * (1 - 엔벨롭)}


rows = []
for _, r in wl.iterrows():
    if 빈칸(r):
        continue
    d = 끝난_날만(get_daily(r["종목코드"], 260))
    time.sleep(1)
    if d.empty or len(d) < 20:
        print(f"{r['종목명']}: 일봉 부족, 건너뜀")
        continue
    ind = 지표(d["close"].astype(float))
    buy = 매수_기준선(r, d)
    if buy is None:
        print(f"{r['종목명']}: {기준_이름(r)} — 매수 목표가를 구하지 못했다")
        continue
    q = get_quote(r["종목코드"])
    time.sleep(0.3)
    현재 = int((q or {}).get("현재가") or d["close"].iloc[-1])
    목표가 = round(buy)
    목표가까지 = 목표가 / 현재 - 1
    row = {
        "종목코드": r["종목코드"],
        "종목명": r["종목명"],
        "매수전략": 기준_이름(r),
        "기준일": d["date"].iloc[-1].strftime("%Y-%m-%d"),
        "종가": int(d["close"].iloc[-1]),
        "현재가": 현재,
        **{k: round(v) for k, v in ind.items()},
        "매수목표가": 목표가,
        "손절가": round(buy * (1 - r["손절률"] / 100)),
        "익절가": round(buy * (1 + r["목표수익률"] / 100)),
        "목표가까지": round(float(목표가까지), 4),
    }
    rows.append(row)
    print(f"{r['종목명']}: 현재 {현재:,} 목표가 {목표가:,} 까지 {목표가까지:+.1%}")

out = pd.DataFrame(rows)
OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
OUT_JSON.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"저장: {OUT_CSV} ({len(out)}종목)")
print(out[["종목명", "현재가", "매수목표가", "손절가", "익절가", "목표가까지"]].to_string(index=False))
