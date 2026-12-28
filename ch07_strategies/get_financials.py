# Chapter 7 사례 ④ — 마법공식 2단계: 한 종목 3개년 재무
# 프롬프트: "애플(AAPL)의 최근 3개년 손익계산서와 재무상태표에서 EBIT, 자본투하(Invested Capital), 순유형자산을 뽑아주는 함수 만들어줘.
#           get_financials(티커) 형태로. 파일명은 get_financials.py로 저장해줘. yfinance로 시작해서 부족한 항목은 어떤 데이터가 필요한지 함께 알려줘."
#
# 부족할 수 있는 항목: 금융·보험사는 EBIT·투하자본 개념이 안 맞아 비어 있다(애초에 제외한다).
# yfinance 재무는 연 4개년 정도만 주고, 항목명이 종목마다 빠지기도 한다. 비면 SEC EDGAR(무료)나 유료 API(FMP 등)를 쓴다.
import yfinance as yf

항목 = {"EBIT": ("income", ["EBIT", "Operating Income"]),
      "투하자본": ("balance", ["Invested Capital"]),
      "순유형자산": ("balance", ["Net Tangible Assets"])}


def get_financials(티커: str, 연수: int = 3) -> dict:
    tk = yf.Ticker(티커)
    표 = {"income": tk.income_stmt, "balance": tk.balance_sheet}
    out, 부족 = {"티커": 티커}, []
    for 이름, (어디, 후보) in 항목.items():
        df = 표[어디]
        행 = next((h for h in 후보 if h in df.index), None)
        if 행 is None:
            부족.append(이름)
            continue
        값 = df.loc[행].dropna().head(연수)                       # 최근 연도부터
        for 연도, v in 값.items():
            out[f"{이름}_{연도.year}"] = float(v)
        out[이름] = float(값.iloc[0]) if len(값) else None
    info = tk.info or {}
    out["시가총액"] = info.get("marketCap")
    out["순차입금"] = (info.get("totalDebt") or 0) - (info.get("totalCash") or 0)
    out["부족한항목"] = ",".join(부족)
    return out


if __name__ == "__main__":
    f = get_financials("AAPL")
    for k, v in f.items():
        print(f"{k}: {v:,.0f}" if isinstance(v, (int, float)) and v is not None else f"{k}: {v}")
    print("\n눈으로 확인: EBIT이 손익계산서 영업이익과 맞는지, 투하자본이 상식적인지.")
