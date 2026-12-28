# Chapter 5 절 02
# 프롬프트: "trade_log.csv를 분석해서 전략별 승률, 손익비(평균수익/평균손실), 기대값을 구해줘.
#           그리고 기대값이 가장 높은 우상향 전략이 무엇인지 알려줘."
import pandas as pd


def 전략별_통계(df: pd.DataFrame, 전략열: str = "매수조건", 수익률열: str = "수익률") -> pd.DataFrame:
    rows = []
    for 전략, g in df.groupby(전략열):
        r = g[수익률열].astype(float)
        이긴 = r[r > 0]
        진 = r[r < 0]
        승률 = len(이긴) / len(r) if len(r) else 0
        평균수익 = 이긴.mean() if len(이긴) else 0.0
        평균손실 = 진.mean() if len(진) else 0.0
        손익비 = 평균수익 / abs(평균손실) if 평균손실 else float("nan")
        # 책 Ch2 절 06의 공식: 기대값 = 승률 × 평균수익 + (1 − 승률) × 평균손실
        기대값 = 승률 * 평균수익 + (1 - 승률) * 평균손실
        rows.append({"전략": 전략, "매매수": len(r), "승률(%)": round(승률 * 100, 1),
                     "평균수익(%)": round(평균수익, 2), "평균손실(%)": round(평균손실, 2),
                     "손익비": round(손익비, 2), "기대값(%)": round(기대값, 2)})
    return pd.DataFrame(rows).sort_values("기대값(%)", ascending=False)


if __name__ == "__main__":
    df = pd.read_csv("trade_log.csv", dtype={"종목코드": str})
    표 = 전략별_통계(df)
    print(표.to_string(index=False))
    best = 표.iloc[0]
    if best["기대값(%)"] > 0:
        print(f"\n기대값이 가장 높은 전략: {best['전략']} (건당 {best['기대값(%)']}%)")
    else:
        print("\n기대값이 플러스인 전략이 아직 없다. 기록을 더 쌓자.")
    if len(df) < 30:
        print(f"참고: 기록이 {len(df)}건뿐이다. 건수가 적으면 우연이 크게 작용한다.")
