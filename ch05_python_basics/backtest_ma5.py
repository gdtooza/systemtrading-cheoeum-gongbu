# Chapter 5 절 06 — 백테스트 직접 만들기
# 프롬프트:
#  ① "yfinance로 삼성전자 최근 3년 일봉 데이터 받아서 아래 전략을 백테스트하는 코드 짜줘.
#     규칙: 종가가 5일 이동평균선을 위로 돌파한 다음 날 시가에 매수, 그날 종가에 매도.
#     매매마다 수익률(%)을 계산하고, 전체 승률·평균수익·평균손실·누적수익률을 출력해줘."
#  ② "위 백테스트에 기대값과 MDD(최대낙폭)도 계산해서 같이 출력해줘."
#  ③ "위 백테스트 결과로 누적 수익 곡선을 그래프로 그려줘."
#  (Ch8 절 04) "백테스트 코드에 매수·매도 수수료 0.015%, 매도 시 증권거래세 0.20% 반영해줘." → 수수료·세금 인자
#
# 미래 정보를 쓰지 않는다(look-ahead bias 방지): 신호는 '오늘 종가'로 판단하고, 주문은 '다음 날 시가'로 넣는다.
import sys
import pandas as pd

FEE = 0.00015   # 매수·매도 수수료 0.015%
TAX = 0.0020    # 매도 시 증권거래세 0.20% (세율은 바뀔 수 있다 — 매년 확인)


def get_data(티커="005930.KS", 기간="3y", start=None, end=None) -> pd.DataFrame:
    import yfinance as yf
    if start:
        df = yf.download(티커, start=start, end=end, progress=False, auto_adjust=False)
    else:
        df = yf.download(티커, period=기간, progress=False, auto_adjust=False)
    df.columns = df.columns.get_level_values(0)
    return df[["Open", "High", "Low", "Close", "Volume"]].dropna()


def run_backtest(df: pd.DataFrame, fee: float = 0.0, tax: float = 0.0) -> pd.DataFrame:
    """매매 1건씩 기록한 표를 돌려준다."""
    d = df.copy()
    d["MA5"] = d["Close"].rolling(5).mean()
    돌파 = (d["Close"].shift(1) <= d["MA5"].shift(1)) & (d["Close"] > d["MA5"])   # 오늘 종가 기준 신호
    trades = []
    idx = list(d.index)
    for i in range(len(idx) - 1):
        if 돌파.iloc[i]:
            매수일 = idx[i + 1]                          # 다음 날
            매수가 = float(d.loc[매수일, "Open"])         # 시가 매수
            매도가 = float(d.loc[매수일, "Close"])        # 그날 종가 매도
            수익률 = (매도가 * (1 - fee - tax) - 매수가 * (1 + fee)) / (매수가 * (1 + fee)) * 100
            trades.append({"매수일": 매수일.strftime("%Y-%m-%d"), "매수가": 매수가, "매도가": 매도가, "수익률(%)": 수익률})
    return pd.DataFrame(trades)


def summarize(trades: pd.DataFrame) -> dict:
    if trades.empty:
        return {"매매수": 0}
    r = trades["수익률(%)"]
    이긴, 진 = r[r > 0], r[r < 0]
    승률 = len(이긴) / len(r)
    평균수익 = 이긴.mean() if len(이긴) else 0.0
    평균손실 = 진.mean() if len(진) else 0.0
    자산곡선 = (1 + r / 100).cumprod()            # 매매마다 전액 투입했다고 가정
    고점 = 자산곡선.cummax()
    mdd = ((자산곡선 / 고점) - 1).min() * 100
    return {
        "매매수": len(r),
        "승률(%)": round(승률 * 100, 1),
        "평균수익(%)": round(평균수익, 2),
        "평균손실(%)": round(평균손실, 2),
        "누적수익률(%)": round((자산곡선.iloc[-1] - 1) * 100, 1),
        "기대값(%)": round(승률 * 평균수익 + (1 - 승률) * 평균손실, 3),   # 책 Ch2 공식
        "MDD(%)": round(mdd, 1),
    }


def plot_equity(trades: pd.DataFrame, 제목="5일선 돌파 백테스트 — 누적 수익 곡선"):
    import matplotlib.pyplot as plt
    plt.rcParams["axes.unicode_minus"] = False
    for f in ("Malgun Gothic", "AppleGothic", "NanumGothic"):   # 한글 폰트 (있는 것 사용)
        try:
            plt.rcParams["font.family"] = f
            break
        except Exception:
            pass
    곡선 = (1 + trades["수익률(%)"] / 100).cumprod()
    plt.figure(figsize=(10, 4))
    plt.plot(pd.to_datetime(trades["매수일"]), (곡선 - 1) * 100)
    plt.title(제목)
    plt.ylabel("누적 수익률(%)")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    비용반영 = "--cost" in sys.argv          # python backtest_ma5.py --cost  → 수수료·세금 반영
    df = get_data()
    trades = run_backtest(df, FEE if 비용반영 else 0, TAX if 비용반영 else 0)
    print(trades.tail(10).round(2).to_string(index=False))
    print()
    for k, v in summarize(trades).items():
        print(f"{k}: {v}")
    print("과거 성과는 미래 수익을 보장하지 않는다.")
    if "--noplot" not in sys.argv and not trades.empty:
        plot_equity(trades)
