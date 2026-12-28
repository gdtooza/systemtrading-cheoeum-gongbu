# Chapter 6 절 04 — 잔고 조회
# 프롬프트: "LS증권 REST API로 주식 잔고 조회하는 get_holdings() 함수 만들어줘. TR은 t0424야.
#           응답에서 추정순자산, 평가금액, 평가손익, 보유종목 리스트를 딕셔너리로 반환.
#           파일명은 get_holdings.py로 저장해줘. API 명세는 첨부한 ls-openapi-tr-guides.json의 t0424 항목 참고."
import logging

from ls_api import call, plain_code, 이름_정리

log = logging.getLogger("trading")


def _num(v, default=0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def get_holdings() -> dict | None:
    """
    {추정순자산, 평가금액, 평가손익, 실현손익, 추정D2예수금, 보유종목: [ {...}, ... ]}
    보유종목이 많으면 연속조회(cts_expcode)로 끝까지 받는다.
    한 번이라도 실패하면 None. 일부만 돌려주면 '안 보이는 종목 = 판 종목'으로 잘못 알 수 있다.
    """
    보유, cts, tr_cont, 요약 = [], "", "N", None
    while True:
        body = {"t0424InBlock": {"prcgb": "1", "chegb": "2", "dangb": "0", "charge": "1", "cts_expcode": cts}}
        data, hdr = call("/stock/accno", "t0424", body, tr_cont=tr_cont, return_headers=True)
        if not data or str(data.get("rsp_cd", "00000")).strip("0"):       # 정상 응답코드는 0으로만 되어 있다
            log.warning(f"[잔고 조회 실패] {(data or {}).get('rsp_cd')} {(data or {}).get('rsp_msg')}")
            return None
        out = data.get("t0424OutBlock") or {}
        if 요약 is None:
            요약 = {"추정순자산": _num(out.get("sunamt")), "평가금액": _num(out.get("tappamt")),
                  "평가손익": _num(out.get("tdtsunik")), "실현손익": _num(out.get("dtsunik")),
                  "추정D2예수금": _num(out.get("sunamt1"))}
        for r in data.get("t0424OutBlock1") or []:
            if _num(r.get("janqty")) <= 0:
                continue
            보유.append({"종목코드": plain_code(r.get("expcode", "")), "종목명": 이름_정리(r.get("hname")),
                       "잔고수량": int(_num(r.get("janqty"))), "매도가능수량": int(_num(r.get("mdposqt"))),
                       "평균단가": _num(r.get("pamt")), "현재가": _num(r.get("price")),
                       "평가금액": _num(r.get("appamt")), "평가손익": _num(r.get("dtsunik")),
                       "수익률": _num(r.get("sunikrt"))})
        cts = out.get("cts_expcode", "")
        if hdr.get("tr_cont") == "Y" and cts:
            tr_cont = "Y"
            continue
        break
    return 요약 | {"보유종목": 보유}


def holding_map() -> dict | None:
    """{종목코드: 보유정보}. 보유 종목이 없으면 {}, 조회에 실패하면 None — 둘은 다르다."""
    h = get_holdings()
    if h is None:
        return None
    return {x["종목코드"]: x for x in h["보유종목"]}


if __name__ == "__main__":
    h = get_holdings()
    if not h:
        print("잔고 조회 실패")
    else:
        print(f"추정순자산 {h['추정순자산']:,.0f} / 평가금액 {h['평가금액']:,.0f} / 평가손익 {h['평가손익']:,.0f}")
        for x in h["보유종목"]:
            print(f"  {x['종목명']}({x['종목코드']}) {x['잔고수량']}주 평단 {x['평균단가']:,.0f} 수익률 {x['수익률']:.2f}%")
