# Chapter 7 사례 ② — 단기매매 분할 매도
# 프롬프트: "매수 후 수익 4%에 도달하면 보유 수량의 70%를 매도, 9%에서 남은 30%를 매도.
#           즉 70·30으로 두 번에 나눠 판다. 산 지 3일이 지나면 4%에서 70%를 팔았든 못 팔았든
#           남은 수량을 전량 정리하는 조건으로 짜줘. 3일은 산 날, 주말, 휴장일을 빼고 세어줘."
# 9%에 닿거나 손절률 이상 빠지면 3일이 되기 전에도 남은 수량 전부.
# 3일 세기: 산 다음 거래일이 1일째다. 월요일에 샀으면 목요일이 3일째다(그 사이 휴장일이 있으면 그만큼 밀린다).
#          그 종목의 일봉이 있는 날만 세므로 휴장일 목록이 따로 필요 없다.
# 저장소 코드는 팔 수량을 계산만 한다. 주문하지 않는다. config.USE_SPLIT_EXIT=True로 켜면 엔진이 조건을 로그에 적는다.
# 엔진이 잔고에서 처음 본 날을 산 날로 본다(증권사 잔고에는 산 날짜가 없다). 그 날짜와 수량을 state/split_state.json에 기억한다.
# 당신이 일부를 직접 팔아 수량이 줄면 다음 단계(9%)를 본다.
import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from get_price import get_daily

STATE = Path(__file__).resolve().parent / "state" / "split_state.json"
단계 = [(0.04, 0.70), (0.09, 0.30)]   # (수익률, 처음 수량 대비 파는 비율) — 책 본문과 같은 70·30
끝 = len(단계)
최대보유일 = 3        # 산 날, 주말, 휴장일을 뺀 거래일


def decide(stage: int, 수익률: float, 보유일: int, 남은수량: int, 처음수량: int, 손절률: float):
    """(팔 수량, 새 stage, 이유). 팔 게 없으면 (0, stage, None). 숫자만 받는 순수 함수."""
    if 남은수량 <= 0:
        return 0, stage, None
    if 수익률 <= -손절률:
        return 남은수량, 끝, "손절"
    if stage >= 끝:
        return 0, stage, None
    목표, 비율 = 단계[stage]
    if stage == 끝 - 1 and 수익률 >= 목표:
        return 남은수량, 끝, f"익절 {int(목표 * 100)}%"
    if 보유일 >= 최대보유일:                     # 4%에서 70%를 팔았든 못 팔았든 남은 것은 모두
        return 남은수량, 끝, f"보유 {최대보유일}일 정리"
    if 수익률 >= 목표:
        return min(남은수량, max(1, round(처음수량 * 비율))), stage + 1, f"익절 {int(목표 * 100)}%"
    return 0, stage, None


def 거래일_세기(산날: str, 오늘: str, 일봉: pd.DataFrame) -> int:
    """산 날 다음부터 오늘까지 장이 열린 날 수. 일봉이 없는 날(주말, 휴장일)은 세지 않는다."""
    if 일봉.empty:
        return 0
    return int(((일봉["date"] > pd.Timestamp(산날)) & (일봉["date"] <= pd.Timestamp(오늘))).sum())


def 보유일_구하기(code: str, 산날: str) -> int:
    """평일로 세어도 3일이 안 됐으면 일봉을 받지 않는다. 일봉을 못 받으면 0(정리하지 않고 다음 바퀴에 다시 본다)."""
    오늘 = date.today().isoformat()
    if np.busday_count(산날, 오늘) < 최대보유일:
        return 0
    if (code, 산날, 오늘) not in _지난것:
        if 거래일_세기(산날, 오늘, get_daily(code, 10)) < 최대보유일:
            return 0
        _지난것.add((code, 산날, 오늘))          # 3일이 지난 종목은 그날 다시 받지 않는다
    return 최대보유일


_지난것 = set()


def _load():
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}


def _save(s):
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")


def check_split_exit(pos: dict, 현재가: float, 손절률_퍼센트: float):
    """strategy_pullback에서 부른다. pos는 get_holdings()의 보유종목 한 줄. → (계산한 수량, 이유)"""
    s = _load()
    code, 잔고 = pos["종목코드"], pos["잔고수량"]
    전 = s.get(code) or {"buy_date": date.today().isoformat(), "init_qty": 잔고}
    st = {"buy_date": 전["buy_date"], "init_qty": max(전["init_qty"], 잔고)}     # 더 샀으면 처음 수량도 늘린다
    if s.get(code) != st:
        s[code] = st
        _save(s)
    stage = 1 if 잔고 < st["init_qty"] else 0
    보유일 = 보유일_구하기(code, st["buy_date"])
    수익률 = 현재가 / pos["평균단가"] - 1
    qty, _, reason = decide(stage, 수익률, 보유일, 잔고, st["init_qty"], 손절률_퍼센트 / 100)
    return qty, reason


def 판_종목_지우기(보유: dict):
    """잔고에 없는 종목의 기록을 지운다. 나중에 다시 사면 새로 센다."""
    s = _load()
    남길것 = {c: v for c, v in s.items() if c in 보유}
    if 남길것 != s:
        _save(남길것)
