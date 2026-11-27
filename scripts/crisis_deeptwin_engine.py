#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
crisis_deeptwin_engine.py — v2.0 Neurosymbolic Hospital Crisis Governance & Decision Engine
===========================================================================================
Dual-Core Cognitive Architecture:
  - Memory Layer (0-Dependency SQLite WAL): 12 Soul Axioms, 10 BIA Functions, 20 FMEA Modes,
    10 Dual Triggers (D-T1..T6, M-T1..T4), 10 RACI Matrix Rows, 4-Yr Seasonal Benchmarks,
    Evolution History, and Auditable Decision Trace Logs.
  - Soul Layer & 5-Loop Prefrontal Harness:
      Loop 1: Binary Value Decoupling Mask (M=1 Preserve / M=0 Reject)
      Loop 2: Pre-Mortem Kill Switch (S>=9 Safety Gate, MUST=0 Gate, True Bank Insolvency Gate)
      Loop 3: Charlie Munger Lollapalooza Cognitive Bias Scanner (6 Hospital Crisis Biases)
      Loop 4: Dialectical Aufheben + Munger 3-Basket Router (YES / NO / TOO TOUGH)
      Loop 5: Conjugate Bayesian Calibration & Quantitative NDB Value Index (New, Different, Better)
  - Strict Containment Guardrail:
      Ships with generalized `DEFAULT_HOSPITAL_PROFILE` (zero internal secrets/PHI).
      Automatically merges gitignored `data/local_hospital_profile.json` when present locally.
"""
from __future__ import annotations

import argparse
import copy
import datetime
import io
import json
import math
import sqlite3
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

if sys.platform == "win32":
    for _stream_name in ("stdout", "stderr"):
        _stream = getattr(sys, _stream_name, None)
        if _stream is not None and hasattr(_stream, "reconfigure"):
            try:
                _stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass

ENGINE_VERSION = "2.0.0"
SKILL_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = SKILL_ROOT / "data"
DEFAULT_DB_PATH = DATA_DIR / "crisis_deeptwin.db"
LOCAL_PROFILE_PATH = DATA_DIR / "local_hospital_profile.json"

# Public-safe generalized reference profile (100-bed acute secondary hospital)
DEFAULT_HOSPITAL_PROFILE: Dict[str, Any] = {
    "hospital_name": "Reference 100-Bed Acute Secondary Hospital",
    "licensed_beds": 108,
    "operating_beds": 100,
    "avg_monthly_rev_eok": 30.00,
    "daily_rev_eok": 1.00,
    "monthly_fixed_cost_eok": 20.00,
    "daily_fixed_cost_eok": 0.66,
    "variable_cost_rate": 0.20,
    "non_operating_net_eok": 0.00,
    "bep_monthly_rev_eok": 25.00,
    "actual_cash_reserve_eok": 85.0,
    "bucket1_safety_cash_eok": 50.0,
    "bucket2_tax_buffer_eok": 10.0,
    "bucket3_strategic_cash_eok": 25.0,
    "dec_seasonal_surge_pct": 20.0,
    "occupancy_triggers": {
        "m_t1_beds": 74,
        "m_t2_beds": 67,
        "m_t3_beds": 59,
        "m_t4_beds": 49,
        "weekend_discharge_warn": 25,
    },
    "seasonal_benchmarks": [
        {
            "year": 2023,
            "oct_rev_eok": 22.0,
            "nov_rev_eok": 23.5,
            "dec_rev_eok": 26.5,
            "nov_salary_eok": 10.5,
            "nov_ebt_eok": 3.8,
            "note": "Synthetic baseline: Q4 winter surge +12.8%",
        },
        {
            "year": 2024,
            "oct_rev_eok": 27.0,
            "nov_rev_eok": 24.0,
            "dec_rev_eok": 29.0,
            "nov_salary_eok": 11.8,
            "nov_ebt_eok": 2.6,
            "note": "Synthetic pre-winter dip (-11.1% MoM) -> Dec rebound (+20.8%)",
        },
        {
            "year": 2025,
            "oct_rev_eok": 26.5,
            "nov_rev_eok": 28.0,
            "dec_rev_eok": 33.6,
            "nov_salary_eok": 12.8,
            "nov_ebt_eok": 3.1,
            "note": "Synthetic growth year -> Dec peak (+20.0%)",
        },
        {
            "year": 2026,
            "oct_rev_eok": 30.5,
            "nov_rev_eok": 27.0,
            "dec_rev_eok": 32.4,
            "nov_salary_eok": 13.8,
            "nov_ebt_eok": 1.6,
            "note": "Synthetic target calibration (+20.0% Dec backcast)",
        },
    ],
}

HAZARD_CATALOG: Dict[str, Dict[str, Any]] = {
    "ransomware_emr": {
        "label": "랜섬웨어·EMR/OCS/PACS 전산 마비",
        "category": "it_continuity",
        "bia_codes": ["BIA-04", "BIA-08", "BIA-09"],
        "default_severity": 8,
        "structural_capex_eok": 1.8,
        "temp_recovery_cost_eok": 0.9,
        "shutdown_fixed_penalty_eok": 1.2,
        "keep_ratio_staged": 0.65,
        "immediate_protocol": [
            "감염 의심 서버·단말기 네트워크 물리적 분리(Air-Gap) 및 백업 스토리지 쓰기 잠금",
            "BIA 30분(0.5h) 이내 비상 수기 처방전·투약 2인 교차확인(Dual-Sign) 및 로컬 PACS 전환",
            "개인정보보호위원회·보건소·KISA 침해사고 법정 통지 요건 즉시 점검",
        ],
    },
    "power_ats_fail": {
        "label": "수술·중환자 한전 정전 및 ATS/비상발전 전환 장애",
        "category": "life_safety_power",
        "bia_codes": ["BIA-02", "BIA-03", "BIA-06", "BIA-07"],
        "default_severity": 9,
        "structural_capex_eok": 3.5,
        "temp_recovery_cost_eok": 1.5,
        "shutdown_fixed_penalty_eok": 2.5,
        "keep_ratio_staged": 0.45,
        "immediate_protocol": [
            "수술실 무정전전원(UPS) 잔여 시간 즉시 계측 및 신규 마취·피부절개 전면 중단",
            "진행 중 수술 최단 안전 종결 및 수동 환기(Ambu-bag)·이동형 모니터 즉시 대기",
            "예비전원 지속시간 < 복구 예상시간 시 중증·산소의존 환자 119·협력병원 긴급 전원 발동",
        ],
    },
    "fire": {
        "label": "병동·특수구역 화재 및 연기 확산",
        "category": "life_safety_fire",
        "bia_codes": ["BIA-01", "BIA-02", "BIA-03", "BIA-05"],
        "default_severity": 10,
        "structural_capex_eok": 6.0,
        "temp_recovery_cost_eok": 4.5,
        "shutdown_fixed_penalty_eok": 4.0,
        "keep_ratio_staged": 0.35,
        "immediate_protocol": [
            "RACE 프로토콜(화재발견-초기소화-방화문폐쇄-수평피난) 0시간 즉시 가동",
            "거동불가 중환자(와상) 수평 방화구획 우선 대피 후 피난시트 계단 수직피난(승강기 탑승 금지)",
            "산소 바이패스 밸브 구역별 통제(의료진 승인 하) 및 소방서 현장지휘소 통합",
        ],
    },
    "medical_gas": {
        "label": "중앙 의료가스(산소·흡인) 공급 압력 저하·중단",
        "category": "life_safety_gas",
        "bia_codes": ["BIA-02", "BIA-03"],
        "default_severity": 10,
        "structural_capex_eok": 2.4,
        "temp_recovery_cost_eok": 1.0,
        "shutdown_fixed_penalty_eok": 1.8,
        "keep_ratio_staged": 0.50,
        "immediate_protocol": [
            "중환자실·수술실·응급실 산소 의존 환자 전수 파악 및 이동형 예비 산소실린더 즉시 연결",
            "산소 소모율(L/min) 대비 보유 실린더 잔여 시간 계산 후 부족 시 즉시 협력병원 전원",
            "비응급 전신마취 수술 즉시 연기 및 매니폴드·기화기 누설 긴급 차단",
        ],
    },
    "flood": {
        "label": "지하 수전설비·저수조·기계실 집중호우 침수",
        "category": "facility_structural",
        "bia_codes": ["BIA-02", "BIA-05", "BIA-06", "BIA-07"],
        "default_severity": 9,
        "structural_capex_eok": 6.0,
        "temp_recovery_cost_eok": 7.0,
        "shutdown_fixed_penalty_eok": 5.0,
        "keep_ratio_staged": 0.40,
        "immediate_protocol": [
            "침수 구역 감전 방지 선제 단전 및 지상 비상발전차·임시 급수차 즉시 연결",
            "차수판 전개·대용량 배수펌프 가동 및 약품·검체 냉장고 비상전원 이관(BIA 4시간 내)",
            "장기 복구(8주+) 예상 시 전면휴원 대신 단계복구+수전설비 상층 이전(5년 기대비용 최소안) 채택",
        ],
    },
    "elevator": {
        "label": "수술실↔병동 수직 이송 승강기 전면 고장",
        "category": "facility_transport",
        "bia_codes": ["BIA-05", "BIA-08"],
        "default_severity": 8,
        "structural_capex_eok": 1.5,
        "temp_recovery_cost_eok": 0.5,
        "shutdown_fixed_penalty_eok": 0.8,
        "keep_ratio_staged": 0.75,
        "immediate_protocol": [
            "승강기 갇힘 환자 유무 즉시 확인 및 유지보수사 비상구출 SLA(30분 내) 호출",
            "수술 후 회복실(PACU) 체류 연장 및 계단 이송장비(Stair Chair) 전담팀 배치",
            "고령·척추·관절 보행불가 외래환자 1층 임시 진료실 배정",
        ],
    },
    "infection_quarantine": {
        "label": "원내 집단감염(CRE·호흡기감염 등) 코호트 병동 격리",
        "category": "clinical_infection",
        "bia_codes": ["BIA-07", "BIA-08", "BIA-10"],
        "default_severity": 9,
        "structural_capex_eok": 1.6,
        "temp_recovery_cost_eok": 0.8,
        "shutdown_fixed_penalty_eok": 2.0,
        "keep_ratio_staged": 0.78,
        "immediate_protocol": [
            "발생 병실·구역 즉시 코호트 격리(신규 입실 동결) 및 접촉자 전수 능동감시·선제검사",
            "전담 간호인력 분리 배치(교차오염 차단) 및 관할 보건소 법정감염병 즉시 신고",
            "유효 가동병상 축소분 반영해 비격리 병동 회전율·낮병동 가동으로 손익 완충",
        ],
    },
    "hira_claim_freeze": {
        "label": "청구 S/W·인증서 마비 또는 대규모 심사 지급보류",
        "category": "financial_billing",
        "bia_codes": ["BIA-09"],
        "default_severity": 7,
        "structural_capex_eok": 0.8,
        "temp_recovery_cost_eok": 0.4,
        "shutdown_fixed_penalty_eok": 0.6,
        "keep_ratio_staged": 0.92,
        "immediate_protocol": [
            "청구 DB 일일 오프라인 소산본 복원 및 BIA 72시간 내 대체 청구 단말기 가동",
            "지급보류 발생 시 보류 사유코드 전수 분해 후 표준 의학적 타당성 소견서 일괄 재청구",
            "공단 요양급여비 입금 지연 기간 중 Bucket-1 안전운전자금 단기 유동성 브릿지 가동",
        ],
    },
}


def load_hospital_profile(
    profile_path: Optional[Path] = None,
    use_local_override: bool = True,
) -> Dict[str, Any]:
    """Load generalized hospital profile, merging optional local override safely."""
    prof = copy.deepcopy(DEFAULT_HOSPITAL_PROFILE)
    candidate = profile_path if profile_path is not None else (LOCAL_PROFILE_PATH if use_local_override else None)
    if candidate is not None and Path(candidate).exists():
        loaded = json.loads(Path(candidate).read_text(encoding="utf-8"))
        for k, v in loaded.items():
            if isinstance(v, dict) and isinstance(prof.get(k), dict):
                prof[k].update(v)
            else:
                prof[k] = v

    # Guard against invalid zero/negative denominators
    prof["operating_beds"] = max(1, int(prof.get("operating_beds", 100)))
    prof["licensed_beds"] = max(prof["operating_beds"], int(prof.get("licensed_beds", 108)))
    prof["variable_cost_rate"] = min(0.85, max(0.01, float(prof.get("variable_cost_rate", 0.20))))
    prof["monthly_fixed_cost_eok"] = max(0.1, float(prof.get("monthly_fixed_cost_eok", 20.0)))
    prof["daily_fixed_cost_eok"] = max(0.01, float(prof.get("daily_fixed_cost_eok", round(prof["monthly_fixed_cost_eok"] / 30.4, 3))))
    prof["daily_rev_eok"] = max(0.01, float(prof.get("daily_rev_eok", 1.0)))
    # Reconcile exact mathematical BEP unless explicitly overridden closely
    cm_ratio = 1.0 - prof["variable_cost_rate"]
    computed_bep = round((prof["monthly_fixed_cost_eok"] - float(prof.get("non_operating_net_eok", 0.0))) / cm_ratio, 2)
    prof["computed_bep_monthly_rev_eok"] = computed_bep
    if "bep_monthly_rev_eok" not in prof or prof["bep_monthly_rev_eok"] <= 0:
        prof["bep_monthly_rev_eok"] = computed_bep
    return prof


def _build_seed_axioms(prof: Dict[str, Any]) -> List[Tuple[str, ...]]:
    b1 = prof["bucket1_safety_cash_eok"]
    b2 = prof["bucket2_tax_buffer_eok"]
    b3 = prof["bucket3_strategic_cash_eok"]
    cash = prof["actual_cash_reserve_eok"]
    m3_beds = prof["occupancy_triggers"]["m_t3_beds"]
    return [
        ("AX-01", "수납기준 공식주의", "Accounting", "Official_Rev == Cash_Discharge_Basis",
         "병원 공식 손익·자금 결산은 수납수입(퇴원·중간수납 확정) 기준으로 통일하며 발생수입(WIP)은 선행 참고치로 분리한다.",
         "주말·월말 퇴원수납 집중도와 재원일수 시계열을 반영해 월말 수납수입을 예측한다.",
         "미퇴원 발생수입(WIP)을 확정 수납매출과 혼입해 착시 흑자를 보고하는 추정 기각"),
        ("AX-02", "현금기준 분별 및 3-Bucket 원칙", "Liquidity",
         f"Reject(YTD_Net_CF_Illusion) & Alarm_If(Bank_Cash < {b1:.1f}억)",
         "연초 0원 기준 누적수지차를 은행 실잔고로 오독하는 착시는 기각하되, 실제 은행잔고가 안전운전자금 미만이면 즉시 경보한다.",
         f"기준 보유현금({cash:.1f}억)을 [안전운전 {b1:.1f}억 / 세무버퍼 {b2:.1f}억 / 전략가용 {b3:.1f}억] 3-Bucket으로 분리 통제",
         "누적수지차 착시로 인한 과잉 패닉 또는 실제 은행잔고 급감을 착시로 덮는 양방향 오류 기각"),
        ("AX-03", "차월 잠식 조기퇴원 금지", "Ward_Ops",
         f"End_Census >= {m3_beds} & Net_2M_EV(Early_Discharge) >= 0",
         "당월 말 수납 숫자를 맞추려 치료 필요 환자를 억지로 조기퇴원시키면 익월 기초병상과 성수기 매출이 파괴된다.",
         "장기재원 환자 월말 중간수납 확정 + 금·토·월 계획입원 확충으로 익월 기초병상 사수",
         "익월 1~2주차 수납매출을 잠식하는 인위적 조기퇴원 독려 기각"),
        ("AX-04", "KT IS/IS NOT 핀포인트 타격", "Leadership", "Strike(IS_Set) & Protect(IS_NOT_Set)",
         "매출 하락 시 전 진료과를 일괄 질책하지 않고 목표 상회 부서(IS NOT)와 실제 병목 부서(IS)를 수학적으로 분리한다.",
         "방어적 과소입원·주말 퇴원절벽·검진 유소견 전환 누수 등 IS 병목만 정밀 교정",
         "고실적 순항 센터(IS NOT)까지 묶어 사기를 꺾는 전사 일괄 압박 기각"),
        ("AX-05", "공헌이익 손실 및 5년 기대비용 기준", "CAPEX_DA",
         f"Loss_CM = dRev * (1 - {prof['variable_cost_rate']:.3f}); argmin E[C_5yr]",
         "진료중단 손실은 변동원가 미발생분을 차감한 공헌이익 감소액과 재발률을 반영한 5년 기대비용 최소화로 평가한다.",
         "전면휴원·단기임시복구·단계복구+근원개선 중 5년 기대비용 argmin 대안 및 보험·임대인 분담 실행",
         "단순 매출액을 순손실로 과대계상하거나 재발위험을 방치하는 근시안 복구 기각"),
        ("AX-06", "근거 기반 설득 × Nudge 원칙", "Clinical", "Fact + Plain_Explain + Nudge -> Optimal_Care",
         "표준진료·인증 지침을 방어적 과소입원·기계적 퇴원으로 과잉 오독하지 않는다.",
         "명확한 검사 근거 + 환자 눈높이 설명 + 적정 입원/낮병동/정밀검사 Nudge 프로토콜 가동",
         "어려운 의학용어만 설명하고 적응증 환자를 귀가시키는 학자형 방어진료 기각"),
        ("AX-07", "단일 지휘권 & 무공백 대행사슬", "Governance", "Acting_Chain = [CEO, Medical_Dir, Exec_Dir]",
         "위기 시 단일 최종결정권(A)으로 지체 없는 결단을 내리되 부재 시 자동 승계 사슬로 공백 0분을 보장한다.",
         "대표원장 부재 시 1순위 의료원장 ➔ 2순위 경영실장 자동 A(최종결정) 승계 발동",
         "야간·휴일 결정권자 불명확으로 인한 수기전환·전원 지연 기각"),
        ("AX-08", "저마진 구간 T6 원가레버리지 증폭", "Purchasing", "Leverage = 1 / max(OPM, 0.01)",
         "영업이익률이 하락한 위기월일수록 원가절감 1원의 매출환산 레버리지가 급증한다.",
         "M-T4 발령 즉시 불급 약품·치료재료 선발주 동결(Freeze) 및 기존 안전재고 우선 소진",
         "매출 급감월에 월말 세금계산서 대량 선입고로 당월 이익을 이중 훼손하는 행위 기각"),
        ("AX-09", "재원환자 보존법칙 & 주말절벽 선제방어", "Census_Physics",
         "N_stay(t+k) = N_stay(t) + Sum(Adm + DayWard - Dis)",
         "금요일 아침 병상 수 착시에 속지 않고 주말 순유출입 보존방정식으로 월요일 아침 병상을 선행 예측한다.",
         "목요일 14시 기준 주말 순감소 예측 시 목·금 계획입원 및 낮병동 선제 배정(M-T2)",
         "금요일 아침 가동률만 보고 주말 대규모 퇴원 공백을 무방비 방치하는 행위 기각"),
        ("AX-10", "생명안전 S>=9 절대 우선 게이트", "Patient_Safety",
         "If Severity >= 9 or T_reserve < T_restore -> IMMEDIATE_GATE",
         "FMEA 총점(RPN)이 낮더라도 생명 직결 치명도(S>=9) 또는 예비전원/산소 부족 시 즉시 비상게이트를 연다.",
         "신규 수술 즉시 중단, 예비 산소·UPS 전환, 중증환자 우선 피난·전원 즉시 집행",
         "발생빈도(O)가 낮다는 이유로 S>=9 생명안전 설비 결함을 일반 모니터링으로 미루는 행위 기각"),
        ("AX-11", "종병승격 인건비 가위효과(J-Curve) 검증", "Strategy_PPA",
         f"Min_12m_Cash(Upgrade) >= {b1:.1f}억 & Pre_Census_Ready",
         "종병 승격·병상 증설 시 고정 인건비는 즉시 급증하고 종별가산 매출은 지연되는 가위효과를 사전 검증한다.",
         "사전 평균재원 목표 달성 및 12개월 J-Curve 최저 현금이 Bucket-1 이상일 때 단계적 승격 집행",
         "병상가동률 부진 상태에서 무리한 인력 선채용으로 안전운전자금을 훼손하는 설익은 승격 기각"),
        ("AX-12", "인식론적 겸손 & Munger TOO TOUGH 보류", "Epistemics",
         "If CI_90_Width > Gate_Width -> Basket = TOO_TOUGH",
         "경과일수 누락·데이터 기준 충돌·미확인 고시 루머 상태에서는 비가역적 결정을 보류하고 핵심 관측치를 먼저 수집한다.",
         "베이지안 사후분포 신뢰구간 산출 후 불확실성 과대 시 TOO TOUGH 분류 및 필수 확인지표(VOI) 제시",
         "불완전·충돌 데이터를 단일 확정치로 간주해 성급한 구조조정이나 패닉 조치를 내리는 행위 기각"),
    ]


def init_database(
    db_path: Path = DEFAULT_DB_PATH,
    profile: Optional[Dict[str, Any]] = None,
    force_rebuild: bool = False,
) -> sqlite3.Connection:
    """Initialize SQLite ontology DB with WAL mode and non-destructive seeding."""
    prof = profile if profile is not None else load_hospital_profile(use_local_override=False)
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=10.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=5000;")
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS soul_tacit_axioms (
        code TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        domain TEXT NOT NULL,
        symbolic_expr TEXT NOT NULL,
        principle TEXT NOT NULL,
        m1_action TEXT NOT NULL,
        m0_reject TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS bia_critical_functions (
        code TEXT PRIMARY KEY,
        func_name TEXT NOT NULL,
        required_resources TEXT NOT NULL,
        mao_hours REAL NOT NULL,
        mao_label TEXT NOT NULL,
        owner_dept TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS fmea_hazard_modes (
        code TEXT PRIMARY KEY,
        track TEXT NOT NULL,
        failure_mode TEXT NOT NULL,
        severity INTEGER NOT NULL,
        occurrence INTEGER NOT NULL,
        detection INTEGER NOT NULL,
        rpn INTEGER NOT NULL,
        gate_status TEXT NOT NULL,
        mitigation TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS trigger_matrix (
        code TEXT PRIMARY KEY,
        track TEXT NOT NULL,
        stage_level INTEGER NOT NULL,
        stage_name TEXT NOT NULL,
        condition_desc TEXT NOT NULL,
        threshold_metric TEXT NOT NULL,
        threshold_val REAL NOT NULL,
        mandatory_action TEXT NOT NULL,
        accountable_role TEXT NOT NULL,
        deadline_label TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS raci_governance (
        code TEXT PRIMARY KEY,
        task_name TEXT NOT NULL,
        ceo TEXT, medical_dir TEXT, exec_dir TEXT,
        facility TEXT, nursing TEXT, admin_billing TEXT, it_team TEXT, external_org TEXT
    );

    CREATE TABLE IF NOT EXISTS seasonal_benchmarks (
        year INTEGER PRIMARY KEY,
        oct_rev_eok REAL,
        nov_rev_eok REAL,
        dec_rev_eok REAL,
        nov_salary_eok REAL,
        nov_ebt_eok REAL,
        note TEXT
    );

    CREATE TABLE IF NOT EXISTS evolution_history (
        iteration INTEGER PRIMARY KEY,
        recorded_at TEXT NOT NULL,
        version_tag TEXT NOT NULL,
        benchmark_passed INTEGER NOT NULL,
        benchmark_total INTEGER NOT NULL,
        rubric_score REAL NOT NULL,
        loss_value REAL NOT NULL,
        key_aufheben_deltas TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS decision_trace_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT NOT NULL,
        mode TEXT NOT NULL,
        input_json TEXT NOT NULL,
        triggered_code TEXT,
        munger_basket TEXT,
        ndb_value_index REAL,
        summary_output TEXT NOT NULL
    );
    """)

    cur.execute("SELECT COUNT(*) FROM soul_tacit_axioms")
    existing_axioms = cur.fetchone()[0]
    if existing_axioms >= 12 and not force_rebuild:
        return conn

    # Seed reference tables cleanly (preserving custom AX-9x learned rules unless force_rebuild)
    if force_rebuild:
        for tbl in (
            "soul_tacit_axioms",
            "bia_critical_functions",
            "fmea_hazard_modes",
            "trigger_matrix",
            "raci_governance",
            "seasonal_benchmarks",
        ):
            cur.execute(f"DELETE FROM {tbl}")

    cur.executemany(
        "INSERT OR REPLACE INTO soul_tacit_axioms VALUES (?,?,?,?,?,?,?)",
        _build_seed_axioms(prof),
    )

    bia_rows = [
        ("BIA-01", "소방·방화구획·수평피난 안전", "소방펌프·스프링클러·방화문·피난시트", 0.0, "0시간 (즉시)", "시설팀·전병동"),
        ("BIA-02", "수술실·중환자 생명유지 감시", "수술실 UPS·ATS 비상발전·마취기·모니터", 0.0, "0시간 (무중단 UPS)", "수술실·마취통증과"),
        ("BIA-03", "중앙 산소·의료가스 공급", "액화산소탱크·예비 산소실린더·압력경보계", 0.0, "0시간 (즉시)", "시설팀·간호부"),
        ("BIA-04", "비상 수기 처방·투약 이중확인 전환", "오프라인 처방양식·투약카트·로컬 PACS", 0.5, "30분 이내", "의료원장·전산·간호부"),
        ("BIA-10", "감염 의심환자 코호트 격리·동선분리", "격리병실·음압/이동형헤파·개인보호구(PPE)", 1.0, "1시간 이내", "감염관리실·간호부"),
        ("BIA-05", "환자 수직·병동 간 안전 이송", "비상승강기·계단이송장비(Stair Chair)·이송팀", 2.0, "2시간 이내", "간호부·시설팀"),
        ("BIA-06", "필수 의약품·혈액·검체 냉장보관", "비상전원 콘센트·온도기록계·보냉컨테이너", 4.0, "4시간 이내", "약제팀·진단검사의학과"),
        ("BIA-07", "입원병동 필수 간호·급수·환자급식", "저수조 급수·비상조명·대체간편급식", 6.0, "6시간 이내", "간호부·영양팀"),
        ("BIA-08", "외래 접수·진료 및 영상 판독", "수기접수대장·진료실 전원·비상 판독뷰어", 24.0, "24시간 이내", "원무팀·진료부"),
        ("BIA-09", "요양급여 심사청구 및 자금 결제", "소산 청구백업DB·대체 청구단말·안전운전자금", 72.0, "72시간 이내", "보험심사팀·경영실"),
    ]
    cur.executemany("INSERT OR REPLACE INTO bia_critical_functions VALUES (?,?,?,?,?,?)", bia_rows)

    fmea_raw = [
        ("FMEA-01", "management", "금·토 집중퇴원 시 목·금 계획입원 백업 부재로 주말·월초 병상절벽 발생", 8, 7, 6, "M-T2 발동: 목요일 14시 주말 순유출 예측 시 계획입원·낮병동 선제 배정"),
        ("FMEA-02", "management", "표준진료·인증 교육 후 일부 진료과 방어적 과소입원·기계적 조기퇴원 오독", 8, 7, 5, "KT PA(IS/IS NOT)로 하락 센터만 분리해 근거기반 Nudge 입원상담 교정"),
        ("FMEA-03", "disaster",   "랜섬웨어 감염으로 EMR·OCS·PACS 동시 마비 및 처방·청구 중단", 8, 5, 6, "망분리·오프라인 불변백업 및 BIA 30분 내 수기처방+2인확인 전환 훈련"),
        ("FMEA-04", "disaster",   "수술 중 한전 정전 발생 + ATS/비상발전기 자동전환 실패", 9, 4, 6, "월 1회 실부하 전환시험 및 수술실 UPS 잔여시간 대비 복구시간 안전마진 검증"),
        ("FMEA-05", "management", "종합검진 유소견자의 본과 외래·정밀검사·수액 클리닉 연결 누수", 6, 8, 5, "검진 유소견 당일 본과 1-Click 패스트트랙 및 AI CRM 해피콜 연결"),
        ("FMEA-06", "billing",    "반복 심사삭감 항목이 처방 진료과에 환류되지 않아 동일 삭감 재발", 6, 6, 6, "월별 과별 삭감 Top 5 피드백 회의 및 청구 전 사전점검(SAMAS) 의무화"),
        ("FMEA-07", "management", "주력 수술과 외래 슬롯 공실 및 유휴 병동 낮병동(6시간) 미활용", 6, 6, 6, "유휴 병동 당일 시술·주사·재활 낮병동 가동 및 과별 책임병상 운영"),
        ("FMEA-08", "billing",    "심평원 급여기준·고시 개정사항 원내 처방코드 미반영으로 대량 삭감", 7, 5, 6, "심평원 고시 상시 모니터링 및 처방 묶음코드 즉시 업데이트"),
        ("FMEA-09", "management", "저마진 위기월에 월말 세금계산서 대량 선입고로 당월 순이익 급락", 8, 4, 6, "M-T4 발동 시 불급 약품·치료재료 선발주 전면 동결(Freeze) 및 재고 소진"),
        ("FMEA-10", "management", "당월 수납실적 보전 목적의 무리한 조기퇴원으로 익월 기초병상 붕괴", 8, 5, 5, "AX-03 차월잠식 차단 게이트: 조기퇴원 금지 및 장기환자 월말 중간수납 실행"),
        ("FMEA-11", "billing",    "수술·시술 별도산정 치료재료 바코드/처방코드 누락", 6, 6, 5, "수술실 불출기록↔원무 청구내역 일일 자동 대사"),
        ("FMEA-12", "disaster",   "원내 다제내성균(CRE)·호흡기 감염 집단발생으로 병동 코호트 폐쇄", 9, 3, 6, "BIA 1시간 내 코호트 격리·접촉자 전수검사·보건소 신고 및 비격리병동 회전율 보완"),
        ("FMEA-13", "disaster",   "지하 수전설비·저수조 집중호우 침수로 장기 진료축소 발생", 9, 3, 6, "차수판·배수펌프 이중화 및 수전설비 상층 이전 5년 기대비용 최적화"),
        ("FMEA-14", "disaster",   "야간 병동 화재 시 와상·거동불가 환자 수평·수직 피난 지연", 10, 3, 5, "방화문 자동폐쇄 점검·수평피난 구역 지정·야간 피난시트 실전훈련"),
        ("FMEA-15", "billing",    "의무기록 내 의학적 타당성 기재 미흡으로 이의신청 기각", 6, 5, 5, "표준 임상사유 기재 템플릿 적용으로 이의신청 회수율 고도화"),
        ("FMEA-16", "disaster",   "중앙 의료가스(산소) 공급 압력 저하·중단", 10, 2, 5, "중환자·수술실 예비 산소실린더 상시 비치 및 일일 압력경보 점검"),
        ("FMEA-17", "disaster",   "수술실↔병동 환자용 승강기 고장으로 수술환자 이송 지연", 8, 5, 3, "승강기 30분 비상구출 SLA 및 계단 이송장비(Stair Chair) 대응팀 가동"),
        ("FMEA-18", "management", "종병 승격 추진 시 병상가동률 미달 상태에서 고정 인건비만 선급증(가위효과)", 9, 3, 5, "AX-11 PPA 게이트: 사전 목표병상 달성 및 12개월 최저현금 안전선 검증 후 집행"),
        ("FMEA-19", "management", "현금흐름표 누적수지차를 은행 실잔고로 오독하거나 실잔고 급감을 착시로 방치", 8, 4, 5, "AX-02 현금기준 분별 게이트(BANK_ACTUAL vs YTD_NET_CF) 의무 입력"),
        ("FMEA-20", "disaster",   "외부 클라우드·벤더 도입 시 환자 민감정보(PHI) 국외/무단 유출 위험", 9, 2, 5, "KT DA MUST 하드게이트: 개인정보보호법·원내 비식별화 미충족 벤더 즉시 탈락"),
    ]
    for code, trk, fm, s, o, d, mit in fmea_raw:
        rpn = s * o * d
        gate = "IMMEDIATE" if (rpn >= 200 or s >= 9) else ("PLANNED" if rpn >= 150 else "MONITOR")
        cur.execute(
            "INSERT OR REPLACE INTO fmea_hazard_modes VALUES (?,?,?,?,?,?,?,?,?)",
            (code, trk, fm, s, o, d, rpn, gate, mit),
        )

    occ = prof["occupancy_triggers"]
    b1 = prof["bucket1_safety_cash_eok"]
    bep = prof["bep_monthly_rev_eok"]
    triggers = [
        ("D-T1", "disaster", 1, "재난 1단계 주의", "기상특보·정전예고·보안경보 수신", "hazard_notice", 1.0,
         "위기관리위 연락망 가동, 비상발전 연료·오프라인 백업·차수판 사전점검", "경영실장", "특보 후 2시간 내"),
        ("D-T2", "disaster", 2, "재난 2단계 경계", "정전 발생(발전기 정상) 또는 EMR·전산 30분 이상 장애", "emr_down_hours", 0.5,
         "즉시 수기 처방·투약 2인확인 전환, 감염 의심망 물리 격리, 예정수술 안전 재평가", "의료원장", "30분 이내"),
        ("D-T3", "disaster", 3, "재난 3단계 심각", "필수 생명안전 기능 일부 상실(발전·산소·급수·코호트격리) 또는 국지 화재", "critical_loss", 1.0,
         "신규 입원·비응급 수술 전면 중단, 예비전원/산소 마진 계측 후 중증환자 전원 확정", "대표원장", "30분 이내"),
        ("D-T4", "disaster", 4, "재난 4단계 중대", "필수기능 24시간 이상 유지 불가 또는 확산 화재·전산 72시간 마비", "outage_hours", 24.0,
         "전면 전원 개시(중증➔이동지원➔안정 순), 외래 중단, 관할 보건소·심평원 공식 보고", "대표원장·위기관리위", "1시간 내 협력병원 연결"),
        ("D-T5", "disaster", 3, "유동성·장기축소 경보", f"복구 14일 초과 또는 실제 은행보유현금이 안전운전자금({b1:.1f}억) 하회", "bank_cash_floor_eok", b1,
         "3-Bucket 비상자금 재편, 재량 CAPEX 전면 보류, 기업휴지보험·임대인 분담 청구 착수", "대표원장·경영실장", "24시간 이내"),
        ("D-T6", "disaster", 4, "근원 복구투자 결단", "복구 예상 8주(56일) 초과 또는 구조적 설비 재발 위험 지속", "recovery_days", 56.0,
         "전면휴원 vs 단계복구 vs 단계복구+근원개선 중 5년 기대비용 최소안(argmin) 채택·집행", "대표원장", "72시간 이내"),
        ("M-T1", "management", 1, "경영 1단계 주의 (Yellow)", f"08:00 재원 {occ['m_t1_beds']}병상 미만", "occupied_beds", float(occ["m_t1_beds"]),
         "아침 회진 대시보드 경보 발송, 퇴원예정 대비 외래 입원대기 매칭, 검진 유소견 당일 안내", "경영실장", "당일 10:00"),
        ("M-T2", "management", 2, "경영 2단계 경계 (Orange)", f"08:00 재원 {occ['m_t2_beds']}병상 미만 또는 주말 퇴원예정 {occ['weekend_discharge_warn']}명 이상", "occupied_beds", float(occ["m_t2_beds"]),
         "목·금 계획입원(수술·시술·정밀검사·수액) 사전배정 의무화 및 유휴병동 6시간 낮병동 즉시 가동", "의료원장", "목요일 14:00 선제발동"),
        ("M-T3", "management", 3, "경영 3단계 심각 (Red)", f"08:00 재원(또는 월요일 예측재원) {occ['m_t3_beds']}병상 미만", "occupied_beds", float(occ["m_t3_beds"]),
         "전 진료과 외래·응급 적응증 환자 원내입원 최우선 발령, KT PA(IS 병목) 일일점검, 월말 중간수납 준비", "대표원장", "즉시 발령"),
        ("M-T4", "management", 4, "경영 4단계 중대 (Black)", f"재원 {occ['m_t4_beds']}병상 미만 또는 월말 수납예측이 손익분기({bep:.2f}억) 근접", "occupied_beds", float(occ["m_t4_beds"]),
         "불급 약품·치료재료 선발주 전면 동결(Freeze), 차월잠식 조기퇴원 엄금, 별도산정 누락 전수 회수", "대표원장·위기관리위", "즉시 발령"),
    ]
    cur.executemany("INSERT OR REPLACE INTO trigger_matrix VALUES (?,?,?,?,?,?,?,?,?,?)", triggers)

    raci_rows = [
        ("RACI-01", "위기 단계 선언·해제 (재난/경영 통합)", "A", "C", "R", "C", "C", "I", "I", "보건소·시청(I)"),
        ("RACI-02", "설비 긴급차단·비상발전·산소예비계통 전환", "I", "I", "A", "R", "I", "-", "C", "한전·소방·가스(C)"),
        ("RACI-03", "전산마비 30분 내 수기처방·투약 2인확인 전환", "I", "A", "C", "-", "R", "R", "R", "EMR벤더·KISA(R)"),
        ("RACI-04", "중증·입원환자 긴급 전원 대상·시점 결정", "A", "R", "C", "-", "R", "C", "-", "협력병원·119(C)"),
        ("RACI-05", "수술·외래 축소·코호트 격리 및 재개 결정", "A", "R", "C", "I", "R", "R", "I", "보건소 방역팀(I)"),
        ("RACI-06", "M-T2 주말 퇴원절벽 방어 (목·금 계획입원·낮병동)", "I", "A", "C", "-", "R", "R", "-", "-"),
        ("RACI-07", "M-T3 비상입원 발령 & KT PA(IS 병목) 집중교정", "A", "R", "R", "-", "C", "C", "-", "-"),
        ("RACI-08", "M-T4 불급 재료 선발주 동결 & 장기환자 중간수납", "A", "I", "R", "-", "I", "R", "-", "주력도매상(I)"),
        ("RACI-09", "심사삭감 FMEA 피드백·SAMAS 사전점검·이의신청", "I", "C", "A", "-", "-", "R", "R", "심평원·건보공단"),
        ("RACI-10", "근원 설비복구·종병승격·벤더선정(KT DA/PPA) 의결", "A", "C", "R", "R", "C", "-", "C", "임대인·금융기관(C)"),
    ]
    cur.executemany("INSERT OR REPLACE INTO raci_governance VALUES (?,?,?,?,?,?,?,?,?,?)", raci_rows)

    for row in prof.get("seasonal_benchmarks", DEFAULT_HOSPITAL_PROFILE["seasonal_benchmarks"]):
        cur.execute(
            "INSERT OR REPLACE INTO seasonal_benchmarks VALUES (?,?,?,?,?,?,?)",
            (
                int(row["year"]),
                float(row["oct_rev_eok"]),
                float(row["nov_rev_eok"]),
                float(row["dec_rev_eok"]),
                float(row["nov_salary_eok"]),
                float(row["nov_ebt_eok"]) if row.get("nov_ebt_eok") is not None else None,
                str(row.get("note", "")),
            ),
        )

    conn.commit()
    return conn


def resolve_acting_authority(ceo_present: bool = True, medical_dir_present: bool = True) -> Dict[str, str]:
    """AX-07 Single Command & Zero-Gap Acting Chain."""
    if ceo_present:
        return {"accountable_leader": "대표원장 (CEO)", "chain_status": "PRIMARY_ACTIVE", "rule": "AX-07"}
    if medical_dir_present:
        return {"accountable_leader": "의료원장 (1순위 직무대행)", "chain_status": "ACTING_TIER_1", "rule": "AX-07"}
    return {"accountable_leader": "경영실장 (2순위 직무대행)", "chain_status": "ACTING_TIER_2", "rule": "AX-07"}


def bayesian_beta_update(alpha0: float, beta0: float, successes: int, trials: int) -> Dict[str, float]:
    """Conjugate Beta-Binomial posterior mean & normal-approx 90% credible interval."""
    a = max(0.5, alpha0 + max(0, successes))
    b = max(0.5, beta0 + max(0, trials - successes))
    mean = a / (a + b)
    var = (a * b) / (((a + b) ** 2) * (a + b + 1.0))
    sd = math.sqrt(max(1e-9, var))
    ci_low = max(0.0, mean - 1.645 * sd)
    ci_high = min(1.0, mean + 1.645 * sd)
    return {
        "posterior_alpha": round(a, 2),
        "posterior_beta": round(b, 2),
        "posterior_mean": round(mean, 4),
        "ci90_low": round(ci_low, 4),
        "ci90_high": round(ci_high, 4),
        "ci90_width": round(ci_high - ci_low, 4),
    }


def bayesian_normal_update(
    prior_mean: float,
    prior_sd: float,
    obs_mean: Optional[float] = None,
    obs_sd: float = 2.0,
) -> Dict[str, float]:
    """Conjugate Normal-Normal posterior for monthly cash revenue forecasting."""
    p_var = max(1e-6, prior_sd ** 2)
    if obs_mean is None:
        post_mean = prior_mean
        post_sd = prior_sd
    else:
        o_var = max(1e-6, obs_sd ** 2)
        post_var = 1.0 / (1.0 / p_var + 1.0 / o_var)
        post_mean = post_var * (prior_mean / p_var + obs_mean / o_var)
        post_sd = math.sqrt(post_var)
    ci_low = post_mean - 1.645 * post_sd
    ci_high = post_mean + 1.645 * post_sd
    return {
        "posterior_mean_eok": round(post_mean, 2),
        "posterior_sd_eok": round(post_sd, 2),
        "ci90_low_eok": round(ci_low, 2),
        "ci90_high_eok": round(ci_high, 2),
        "ci90_width_eok": round(ci_high - ci_low, 2),
    }


def _log_trace(
    conn: sqlite3.Connection,
    mode: str,
    payload: Dict[str, Any],
    trig_code: str,
    basket: str,
    ndb_score: float,
    summary: str,
) -> None:
    conn.execute(
        "INSERT INTO decision_trace_logs (created_at,mode,input_json,triggered_code,munger_basket,ndb_value_index,summary_output) VALUES (?,?,?,?,?,?,?)",
        (
            datetime.datetime.now().isoformat(timespec="seconds"),
            mode,
            json.dumps(payload, ensure_ascii=False),
            trig_code,
            basket,
            round(ndb_score, 1),
            summary,
        ),
    )
    conn.commit()


def diagnose_management_crisis(
    conn: sqlite3.Connection,
    beds: int,
    weekend_dis: int = 20,
    proj_rev_eok: Optional[float] = None,
    reported_cash_eok: Optional[float] = None,
    cash_basis: str = "BANK_ACTUAL",
    planned_weekend_adm: int = 8,
    day_ward_patients: int = 0,
    early_discharge_proposal: int = 0,
    early_discharge_Immediate_cash_eok: float = 0.0,
    mtd_cash_rev_eok: Optional[float] = None,
    elapsed_days: Optional[int] = None,
    total_days_in_month: int = 30,
    accrual_wip_rev_eok: Optional[float] = None,
    unverified_policy_rumor: bool = False,
    ceo_present: bool = True,
    profile: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Full 5-Loop Management & Occupancy Crisis Deep Twin Solver:
      - Discriminates YTD Net Cashflow illusion (`AX-02`) vs True Bank Insolvency (`D-T5`)
      - Applies Census Conservation Law across weekend/month-end transitions (`AX-09`)
      - Evaluates Premature-Discharge Cannibalization 2-month EV (`AX-03`)
      - Computes Bayesian Month-End Cash Posterior & Munger `TOO TOUGH` epistemic gate (`AX-12`)
    """
    prof = profile if profile is not None else load_hospital_profile(use_local_override=False)
    op_beds = max(1, int(prof["operating_beds"]))
    beds = max(0, int(beds))
    weekend_dis = max(0, int(weekend_dis))
    planned_weekend_adm = max(0, int(planned_weekend_adm))
    day_ward_patients = max(0, int(day_ward_patients))
    early_discharge_proposal = max(0, int(early_discharge_proposal))

    occ_pct = round(beds / op_beds * 100.0, 1)
    authority = resolve_acting_authority(ceo_present=ceo_present)
    biases_detected: List[str] = []
    kill_switches: List[str] = []
    voi_questions: List[str] = []

    # 1. Bayesian Month-End Cash Forecast & Epistemic Conflict Check (AX-01, AX-12)
    prior_rev = float(prof["avg_monthly_rev_eok"]) * 0.92
    epistemic_conflict = False
    obs_extrapolated: Optional[float] = None
    obs_sd = 1.1

    if proj_rev_eok is not None:
        obs_extrapolated = max(0.0, float(proj_rev_eok))
        obs_sd = 0.65
    elif mtd_cash_rev_eok is not None:
        if elapsed_days is None or elapsed_days <= 0:
            epistemic_conflict = True
            obs_sd = 3.2
            voi_questions.append("월중 누적 수납액의 정확한 경과일수(day_of_month) 및 잔여 주말/말일 일수 확인 필요")
        else:
            safe_total = max(elapsed_days, total_days_in_month)
            # Month-end spike factor (~1.065 when past day 20 due to month-end discharge clustering)
            end_boost = 1.065 if elapsed_days >= 20 else 1.02
            obs_extrapolated = max(0.0, (float(mtd_cash_rev_eok) / elapsed_days) * safe_total * end_boost)
            obs_sd = max(0.7, 2.6 * (1.0 - elapsed_days / (safe_total + 2.0)))

    if accrual_wip_rev_eok is not None and obs_extrapolated is None and mtd_cash_rev_eok is not None:
        if abs(float(accrual_wip_rev_eok) - float(mtd_cash_rev_eok)) >= 4.0:
            epistemic_conflict = True
            biases_detected.append("Accrual-vs-Cash Basis Confusion (발생수입 WIP ↔ 수납수입 미분리 혼선)")
            voi_questions.append("미퇴원 재원환자 중간수납 대상액(WIP) 및 퇴원예정 스케줄 확정치 필요")

    if unverified_policy_rumor:
        epistemic_conflict = True
        obs_sd = max(obs_sd, 2.8)
        biases_detected.append("Availability / Rumor Cascade Bias (미확인 심평원·정책 루머 과민반응)")
        voi_questions.append("심평원 공식 고시 번호(HIRA Notice ID) 및 시행일자 원문 대조 필요")

    bayes_rev = bayesian_normal_update(
        prior_rev,
        prior_sd=2.4 if epistemic_conflict else 1.15,
        obs_mean=obs_extrapolated,
        obs_sd=obs_sd,
    )
    effective_rev_eok = obs_extrapolated if proj_rev_eok is not None else bayes_rev["posterior_mean_eok"]

    # 2. AX-02 Cash Basis Discrimination vs True Liquidity Insolvency (TC-01 Fix!)
    cash_basis_norm = (cash_basis or "BANK_ACTUAL").upper().strip()
    b1_floor = float(prof["bucket1_safety_cash_eok"])
    profile_cash = float(prof["actual_cash_reserve_eok"])
    cash_illusion_gate: Optional[str] = None
    liquidity_breach: Optional[str] = None

    if reported_cash_eok is None:
        real_cash = profile_cash
    elif cash_basis_norm == "YTD_NET_CF":
        real_cash = profile_cash
        biases_detected.append("YTD Cashflow Anchoring Illusion (현금흐름표 누적수지차 실잔고 오독)")
        cash_illusion_gate = (
            f"[AX-02 착시 억제 게이트] 입력치 {reported_cash_eok:.2f}억 원(기준=YTD_NET_CF)은 연초 0원 기준 당기 누적수지차이므로 "
            f"실제 유동성 지표에서 기각(M=0). 기준 실보유현금 {real_cash:.1f}억 원(안전운전자금 {b1_floor:.1f}억 원) 적용."
        )
    elif cash_basis_norm == "UNKNOWN":
        real_cash = float(reported_cash_eok)
        epistemic_conflict = True
        voi_questions.append("보고된 현금 수치가 전 은행 계좌 실잔고 합계(BANK_ACTUAL)인지 현금흐름표 누적수지차(YTD_NET_CF)인지 확인 필요")
        if real_cash < b1_floor:
            liquidity_breach = f"[잠정 D-T5 경계] 기준 미확인 현금({real_cash:.2f}억)이 안전운전자금({b1_floor:.1f}억) 하회 — 계좌잔고 즉시 대사 요망"
    else:
        # BANK_ACTUAL: Never overwrite true low cash! Fire D-T5 if below Bucket-1 safety floor!
        real_cash = max(0.0, float(reported_cash_eok))
        if real_cash < b1_floor:
            liquidity_breach = (
                f"[D-T5 실제 유동성 마지노선 침범!] 실보유 은행잔고({real_cash:.2f}억 원)가 "
                f"필수 안전운전자금 Bucket-1({b1_floor:.1f}억 원) 미만으로 하락했습니다. 재량 CAPEX 전면 동결 및 비상 유동성 방어 발동!"
            )
            kill_switches.append("D-T5_TRUE_BANK_CASH_BELOW_BUCKET1")

    # 3. AX-09 Census Conservation Law across Weekend / Early Discharge
    dayward_bed_equiv = round(day_ward_patients * 0.5, 1)
    projected_monday_beds = max(
        0,
        int(round(beds + planned_weekend_adm + dayward_bed_equiv - weekend_dis - early_discharge_proposal)),
    )
    occ_trig = prof["occupancy_triggers"]
    admission_deficit_for_safe_monday = max(0, int(occ_trig["m_t2_beds"]) - projected_monday_beds)
    if beds >= occ_trig["m_t1_beds"] and projected_monday_beds < occ_trig["m_t3_beds"]:
        biases_detected.append("Static Snapshot Blindness (금요일 아침 병상 착시 — 주말 순유출 월요일 절벽 간과)")

    # 4. AX-03 Premature-Discharge Cannibalization Evaluator (TC-03)
    cannibalization_eval: Optional[Dict[str, Any]] = None
    if early_discharge_proposal > 0:
        surge_mult = 1.0 + float(prof["dec_seasonal_surge_pct"]) / 100.0
        # Average 5-day lost stay in next month per prematurely discharged inpatient
        daily_inpatient_rev_per_bed = (float(prof["daily_rev_eok"]) * 0.70) / max(65.0, op_beds * 0.72)
        next_month_lost_rev = round(early_discharge_proposal * 5.5 * daily_inpatient_rev_per_bed * surge_mult, 2)
        imm_gain = round(
            early_discharge_Immediate_cash_eok
            if early_discharge_Immediate_cash_eok > 0
            else early_discharge_proposal * 3.2 * daily_inpatient_rev_per_bed,
            2,
        )
        net_2m_ev = round(imm_gain - next_month_lost_rev, 2)
        rejected = net_2m_ev < 0 or (beds - early_discharge_proposal) < occ_trig["m_t3_beds"]
        cannibalization_eval = {
            "early_discharge_count": early_discharge_proposal,
            "immediate_cash_gain_eok": imm_gain,
            "next_month_cannibalized_rev_eok": next_month_lost_rev,
            "net_2month_ev_eok": net_2m_ev,
            "post_proposal_census": max(0, beds - early_discharge_proposal),
            "decision": "REJECT_M0" if rejected else "CONDITIONAL_ALLOW",
            "alternative_M1": "장기재원 환자 월말 중간수납 확정 + 신규 외래/응급 입원 보충 (익월 기초병상 보존)",
        }
        if rejected:
            biases_detected.append("Cannibalization Myopia / Goodhart's Law (당월 수납 숫자 맞추기용 조기퇴원 차월 잠식)")
            kill_switches.append("AX-03_PREMATURE_DISCHARGE_CANNIBALIZATION")

    # 5. Determine Effective M-Trigger Stage (incorporating BOTH current & Monday conservation census + liquidity!)
    bep_rev = float(prof["bep_monthly_rev_eok"])
    effective_census_min = min(beds, projected_monday_beds)

    if liquidity_breach is not None and cash_basis_norm == "BANK_ACTUAL":
        trig_code = "D-T5"
    elif effective_census_min <= occ_trig["m_t4_beds"] or (effective_rev_eok <= bep_rev + 0.6 and not epistemic_conflict):
        trig_code = "M-T4"
    elif effective_census_min < occ_trig["m_t3_beds"] or (effective_rev_eok < bep_rev + 2.5 and not epistemic_conflict):
        trig_code = "M-T3"
    elif effective_census_min < occ_trig["m_t2_beds"] or weekend_dis >= occ_trig["weekend_discharge_warn"]:
        trig_code = "M-T2"
    elif effective_census_min < occ_trig["m_t1_beds"]:
        trig_code = "M-T1"
    else:
        trig_code = "NORMAL"

    cur = conn.cursor()
    trig_row = None
    if trig_code != "NORMAL":
        cur.execute(
            "SELECT code, stage_name, condition_desc, mandatory_action, accountable_role, deadline_label FROM trigger_matrix WHERE code=?",
            (trig_code,),
        )
        trig_row = cur.fetchone()

    # 6. Zero-Division Safe CVP & T6 Cost Leverage (AX-08)
    var_cost = effective_rev_eok * float(prof["variable_cost_rate"])
    fixed_cost = float(prof["monthly_fixed_cost_eok"])
    est_op_profit = effective_rev_eok - fixed_cost - var_cost
    est_ebt = est_op_profit + float(prof.get("non_operating_net_eok", 0.0))
    if effective_rev_eok <= 0.01:
        raw_opm = -1.0
        t6_leverage = 100.0
    else:
        raw_opm = est_op_profit / effective_rev_eok
        t6_leverage = round(1.0 / max(0.01, raw_opm), 1) if raw_opm > 0 else 50.0
    next_month_target_eok = round(effective_rev_eok * (1.0 + float(prof["dec_seasonal_surge_pct"]) / 100.0), 2)

    # 7. Charlie Munger 3-Basket Router (Kill-Switch NO > Epistemic TOO TOUGH > YES) & NDB Value Index
    if kill_switches:
        munger_basket = "NO"
    elif epistemic_conflict or bayes_rev["ci90_width_eok"] >= 4.5:
        munger_basket = "TOO TOUGH"
    else:
        munger_basket = "YES"

    new_score = 94.0 if (cash_illusion_gate or cannibalization_eval or admission_deficit_for_safe_monday > 0) else 88.0
    diff_score = 95.0 if biases_detected else 90.0
    better_score = min(98.0, max(62.0, 82.0 + (projected_monday_beds - 55) * 0.4))
    ndb_index = round(0.35 * new_score + 0.30 * diff_score + 0.35 * better_score, 1)

    m1_actions = [
        f"[{trig_code} · 최종결정권 A={authority['accountable_leader']}] {trig_row[3] if trig_row else '표준 병상 회전 및 일일 모니터링 유지'}",
        f"[AX-09 재원보존 예측] 금요일 {beds}병상 ➔ 월요일 아침 {projected_monday_beds}병상 예측"
        + (f" (안전선 방어 위해 계획입원·낮병동 +{admission_deficit_for_safe_monday}병상 즉시 보충)" if admission_deficit_for_safe_monday > 0 else " (주말 수지 균형 양호)"),
        f"[AX-08 원가레버리지 {t6_leverage}배] 추정 세전이익 {est_ebt:.2f}억 · 차월 계절성 역산목표 {next_month_target_eok:.2f}억",
    ]
    if munger_basket == "TOO TOUGH":
        m1_actions.insert(0, f"[AX-12 Munger TOO TOUGH 보류] 비가역적 긴축·구조조정 보류 — 핵심 관측치(VOI) {len(voi_questions)}건 즉시 확인 후 재판정")

    m0_rejects = [
        "당월 수납 실적을 맞추기 위한 치료환자 인위적 조기퇴원 (차월 기초병상 잠식)",
        "고실적 순항 부서(IS NOT)까지 묶은 무차별 일괄 압박",
    ]
    if cash_illusion_gate:
        m0_rejects.append(cash_illusion_gate)
    if liquidity_breach:
        m0_rejects.append(liquidity_breach)
    if cannibalization_eval and cannibalization_eval["decision"] == "REJECT_M0":
        m0_rejects.append(
            f"[AX-03 조기퇴원 기각] {early_discharge_proposal}명 조기퇴원 시 당월 +{cannibalization_eval['immediate_cash_gain_eok']}억이나 "
            f"익월 -{cannibalization_eval['next_month_cannibalized_rev_eok']}억 손실 (2개월 순기대치 {cannibalization_eval['net_2month_ev_eok']}억 < 0)"
        )

    result = {
        "mode": "MANAGEMENT_CRISIS_DIAGNOSIS",
        "engine_version": ENGINE_VERSION,
        "authority": authority,
        "munger_3_basket": munger_basket,
        "kill_switches": kill_switches,
        "lollapalooza_biases_detected": biases_detected,
        "voi_missing_observables": voi_questions,
        "metrics": {
            "occupied_beds": beds,
            "operating_beds": op_beds,
            "occupancy_pct": occ_pct,
            "weekend_planned_discharges": weekend_dis,
            "planned_weekend_admissions": planned_weekend_adm,
            "day_ward_patients": day_ward_patients,
            "projected_monday_08_beds": projected_monday_beds,
            "monday_admission_deficit": admission_deficit_for_safe_monday,
            "projected_cash_revenue_eok": round(effective_rev_eok, 2),
            "bayesian_revenue_posterior": bayes_rev,
            "bep_revenue_eok": bep_rev,
            "estimated_ebt_eok": round(est_ebt, 2),
            "estimated_opm_pct": round(raw_opm * 100.0, 1),
            "t6_cost_leverage_multiple": t6_leverage,
            "verified_cash_reserve_eok": round(real_cash, 2),
            "bucket1_safety_floor_eok": b1_floor,
            "cash_runway_days": int(real_cash / float(prof["daily_fixed_cost_eok"])),
            "next_month_seasonal_target_eok": next_month_target_eok,
        },
        "cash_illusion_gate": cash_illusion_gate,
        "liquidity_breach_alert": liquidity_breach,
        "cannibalization_audit": cannibalization_eval,
        "triggered_stage": {
            "code": trig_row[0] if trig_row else "NORMAL",
            "name": trig_row[1] if trig_row else "정상 순항 구간",
            "action": trig_row[3] if trig_row else "평시 표준진료 및 일일 모니터링 유지",
            "accountable": authority["accountable_leader"] if trig_code in ("M-T3", "M-T4", "D-T5") else (trig_row[4] if trig_row else "경영실장"),
            "deadline": trig_row[5] if trig_row else "상시",
        },
        "jev_3sec_cockpit": {
            "M1_recommend": m1_actions,
            "M0_reject": m0_rejects,
            "ndb_value_breakdown": {"new": new_score, "different": diff_score, "better": round(better_score, 1)},
            "ndb_health_score": ndb_index,
        },
    }

    _log_trace(
        conn,
        "MANAGEMENT",
        {"beds": beds, "monday_beds": projected_monday_beds, "rev_eok": round(effective_rev_eok, 2), "cash_basis": cash_basis_norm},
        trig_code,
        munger_basket,
        ndb_index,
        f"{trig_code} | MonBeds={projected_monday_beds} | Basket={munger_basket}",
    )
    return result


def diagnose_disaster_crisis(
    conn: sqlite3.Connection,
    hazard: str = "ransomware_emr",
    downtime_hours: Optional[float] = None,
    downtime_days: Optional[float] = None,
    ups_reserve_min: Optional[float] = None,
    oxygen_reserve_min: Optional[float] = None,
    est_restore_min: Optional[float] = None,
    active_surgeries: int = 0,
    isolated_ward_beds: int = 0,
    current_occupied_beds: int = 75,
    severity_override: Optional[int] = None,
    occurrence_override: int = 3,
    detection_override: int = 5,
    ceo_present: bool = True,
    medical_dir_present: bool = True,
    profile: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    All-Hazards (8 Hazards) BIA MAO Breach + Life-Safety Reserve Margin + Infection Cohort + 5-Yr Expected Cost DA.
    Supports exact sub-hour IT/Power outages without clamping distortion.
    """
    prof = profile if profile is not None else load_hospital_profile(use_local_override=False)
    hz_key = hazard.lower().strip()
    # Alias mapping for ergonomic CLI invocation
    alias_map = {
        "ransomware": "ransomware_emr",
        "emr": "ransomware_emr",
        "power": "power_ats_fail",
        "ats": "power_ats_fail",
        "gas": "medical_gas",
        "oxygen": "medical_gas",
        "infection": "infection_quarantine",
        "infection_cre_covid": "infection_quarantine",
        "cre": "infection_quarantine",
        "billing": "hira_claim_freeze",
    }
    hz_key = alias_map.get(hz_key, hz_key)
    hz_meta = HAZARD_CATALOG.get(hz_key, HAZARD_CATALOG["ransomware_emr"])

    if downtime_hours is not None:
        dt_hours = max(0.0, float(downtime_hours))
    elif downtime_days is not None:
        dt_hours = max(0.0, float(downtime_days) * 24.0)
    else:
        dt_hours = 24.0
    dt_days = round(dt_hours / 24.0, 4)

    authority = resolve_acting_authority(ceo_present=ceo_present, medical_dir_present=medical_dir_present)

    # 1. Exact BIA MAO Breach Evaluation
    cur = conn.cursor()
    placeholders = ",".join("?" for _ in hz_meta["bia_codes"])
    cur.execute(
        f"SELECT code, func_name, mao_hours, mao_label, owner_dept FROM bia_critical_functions WHERE code IN ({placeholders}) ORDER BY mao_hours ASC",
        tuple(hz_meta["bia_codes"]),
    )
    bia_targets = cur.fetchall()
    breached_bia = []
    upcoming_bia = []
    for code, fname, mao_h, mao_lbl, owner in bia_targets:
        item = {"code": code, "function": fname, "mao_hours": mao_h, "mao_label": mao_lbl, "owner": owner}
        if dt_hours >= mao_h and dt_hours > 0:
            breached_bia.append(item)
        elif mao_h == 0.0 and hz_meta["default_severity"] >= 9:
            breached_bia.append(item)
        else:
            upcoming_bia.append(item)

    # 2. FMEA S>=9 Immediate Override & UPS / Oxygen Survival Margin Check (TC-05)
    sev = int(severity_override) if severity_override is not None else int(hz_meta["default_severity"])
    occ = max(1, min(10, int(occurrence_override)))
    det = max(1, min(10, int(detection_override)))
    rpn = sev * occ * det
    fmea_gate = "IMMEDIATE" if (rpn >= 200 or sev >= 9) else ("PLANNED" if rpn >= 150 else "MONITOR")
    gate_reason = "S>=9_LIFE_SAFETY_OVERRIDE" if (sev >= 9 and rpn < 200) else ("RPN>=200" if rpn >= 200 else "STANDARD")

    reserve_survival_audit: Optional[Dict[str, Any]] = None
    life_safety_deficit = False
    restore_m = float(est_restore_min) if est_restore_min is not None else dt_hours * 60.0
    if ups_reserve_min is not None or oxygen_reserve_min is not None:
        avail_m = min(
            [x for x in (ups_reserve_min, oxygen_reserve_min) if x is not None]
        )
        margin_m = round(float(avail_m) - restore_m, 1)
        life_safety_deficit = margin_m < 0
        reserve_survival_audit = {
            "available_reserve_min": float(avail_m),
            "estimated_restore_min": round(restore_m, 1),
            "safety_margin_min": margin_m,
            "active_surgeries": int(active_surgeries),
            "status": "CRITICAL_DEFICIT_EVACUATE" if life_safety_deficit else "MARGIN_ADEQUATE",
            "mandatory_action": (
                "신규 절개 즉시 중단, 진행 수술 최단 마감·수동환기 전환 및 중증환자 긴급 전원 발동!"
                if life_safety_deficit
                else "예비 계통 유지 하에 복구 진행 및 10분 단위 잔량 계측"
            ),
        }

    # 3. Infection Quarantine Cohort Capacity Lock (TC-06)
    cohort_audit: Optional[Dict[str, Any]] = None
    op_beds = int(prof["operating_beds"])
    if hz_key == "infection_quarantine" or isolated_ward_beds > 0:
        locked = min(op_beds, max(0, int(isolated_ward_beds if isolated_ward_beds > 0 else 16)))
        eff_beds = max(1, op_beds - locked)
        eff_occ_pct = round(min(current_occupied_beds, eff_beds) / eff_beds * 100.0, 1)
        daily_bed_cm = (float(prof["daily_rev_eok"]) * 0.70 / op_beds) * (1.0 - float(prof["variable_cost_rate"]))
        cohort_cm_loss = round(locked * daily_bed_cm * max(1.0, dt_days), 2)
        cohort_audit = {
            "nominal_operating_beds": op_beds,
            "isolated_cohort_beds": locked,
            "effective_operating_beds": eff_beds,
            "effective_occupancy_pct": eff_occ_pct,
            "cohort_contribution_margin_loss_eok": cohort_cm_loss,
            "statutory_reporting": "관할 보건소 감염병 즉시 신고 + 접촉자 능동감시 + 전담 간호사 동선 완전 분리",
        }

    # 4. Trigger Classification (Sub-day IT vs Life-Safety vs Long-Term Structural)
    if dt_days >= 56.0:
        d_trig_code = "D-T6"
    elif dt_days >= 14.0:
        d_trig_code = "D-T5"
    elif dt_hours >= 24.0 and hz_meta["category"] != "financial_billing":
        d_trig_code = "D-T4"
    elif life_safety_deficit or sev >= 9 or hz_key == "infection_quarantine":
        d_trig_code = "D-T3"
    elif dt_hours >= 0.5:
        d_trig_code = "D-T2"
    else:
        d_trig_code = "D-T1"

    cur.execute("SELECT stage_name, mandatory_action, deadline_label FROM trigger_matrix WHERE code=?", (d_trig_code,))
    t_info = cur.fetchone()

    # 5. Hazard-Proportional Contribution Margin Loss & True argmin 5-Yr Expected Cost DA (AX-05)
    daily_rev = float(prof["daily_rev_eok"])
    cm_rate = 1.0 - float(prof["variable_cost_rate"])
    keep_staged = float(hz_meta["keep_ratio_staged"])

    if dt_hours < 24.0:
        # Sub-day incident: operational continuity response only (ZERO bogus facility reconstruction CAPEX!)
        cm_loss_subday = round(daily_rev * dt_days * (1.0 - keep_staged) * cm_rate, 3)
        da_comparison = {
            "regime": "SUB_DAY_CONTINUITY_RESPONSE",
            "estimated_subday_cm_loss_eok": cm_loss_subday,
            "structural_capex_applied_eok": 0.0,
            "selected_M1": "즉시 BIA 비상연속성 프로토콜 가동 (수기전환·예비계통·망격리)",
            "note": "24시간 미만 단기 장애이므로 장기 휴원/시설재건축 CAPEX를 과대 계상하지 않고 BIA 무중단 대응에 집중함.",
        }
    else:
        # Multi-day outage: evaluate 3 recovery options with true argmin over 5-year expected cost
        pen_close = float(hz_meta["shutdown_fixed_penalty_eok"])
        temp_fix = float(hz_meta["temp_recovery_cost_eok"])
        root_capex = float(hz_meta["structural_capex_eok"])

        opt1_cm = daily_rev * dt_days * cm_rate
        opt1_1st = round(opt1_cm + pen_close + opt1_cm * 0.25, 2)
        opt1_5yr = round(opt1_1st * 1.25, 2)

        opt2_cm = daily_rev * (dt_days * 1.25) * (1.0 - keep_staged) * cm_rate
        opt2_1st = round(opt2_cm + temp_fix + opt2_cm * 0.08, 2)
        opt2_5yr = round(opt2_1st * 1.25, 2)

        opt3_1st = round(opt2_1st + root_capex, 2)
        opt3_recur = round(daily_rev * min(14.0, dt_days * 0.25) * 0.25 * cm_rate + root_capex * 0.15, 2)
        opt3_5yr = round(opt3_1st + 0.12 * opt3_recur, 2)

        candidates = [
            ("① 전면휴원 후 복구", opt1_1st, opt1_5yr),
            (f"② 단계복구 (진료 {int(keep_staged*100)}% 유지)", opt2_1st, opt2_5yr),
            (f"③ 단계복구 + 근원개선 투자(+{root_capex:.1f}억)", opt3_1st, opt3_5yr),
        ]
        best_label, _, best_5yr = min(candidates, key=lambda x: x[2])
        da_comparison = {
            "regime": "MULTI_DAY_5YR_EXPECTED_COST_DA",
            "1_전면휴원": {"1회차_공헌이익기준_eok": opt1_1st, "5년_기대비용_eok": opt1_5yr},
            "2_단계복구": {"1회차_공헌이익기준_eok": opt2_1st, "5년_기대비용_eok": opt2_5yr},
            "3_단계복구_근원개선": {"1회차_공헌이익기준_eok": opt3_1st, "5년_기대비용_eok": opt3_5yr},
            "selected_M1": best_label,
            "selected_5yr_expected_cost_eok": best_5yr,
            "note": f"AX-05 적용: 변동원가({prof['variable_cost_rate']*100:.1f}%) 미발생분 차감 공헌이익 손실 및 5년 기대비용 argmin 채택",
        }

    munger_basket = "NO" if life_safety_deficit else "YES"
    ndb_score = 95.2 if fmea_gate == "IMMEDIATE" else 91.5

    res = {
        "mode": "DISASTER_CRISIS_DIAGNOSIS",
        "engine_version": ENGINE_VERSION,
        "hazard_key": hz_key,
        "hazard_label": hz_meta["label"],
        "downtime_hours": round(dt_hours, 2),
        "downtime_days": round(dt_days, 3),
        "triggered_stage": {
            "code": d_trig_code,
            "name": t_info[0] if t_info else d_trig_code,
            "mandatory_action": t_info[1] if t_info else "",
            "deadline": t_info[2] if t_info else "즉시",
        },
        "authority": authority,
        "munger_3_basket": munger_basket,
        "fmea_evaluation": {
            "severity": sev,
            "occurrence": occ,
            "detection": det,
            "rpn": rpn,
            "gate_status": fmea_gate,
            "gate_reason": gate_reason,
        },
        "bia_breached_functions": breached_bia,
        "bia_upcoming_watch": upcoming_bia,
        "reserve_survival_audit": reserve_survival_audit,
        "infection_cohort_audit": cohort_audit,
        "immediate_field_protocol": hz_meta["immediate_protocol"],
        "real_cash_runway_days": int(float(prof["actual_cash_reserve_eok"]) / float(prof["daily_fixed_cost_eok"])),
        "da_5yr_cost_comparison_eok": da_comparison,
        "ndb_health_score": ndb_score,
    }

    _log_trace(
        conn,
        "DISASTER",
        {"hazard": hz_key, "downtime_hours": dt_hours, "ceo_present": ceo_present},
        d_trig_code,
        munger_basket,
        ndb_score,
        f"{d_trig_code} | Gate={fmea_gate} | A={authority['accountable_leader']}",
    )
    return res


def run_kt_sa(
    issues: List[Dict[str, Any]],
    ceo_present: bool = True,
    medical_dir_present: bool = True,
) -> Dict[str, Any]:
    """Kepner-Tregoe Situation Appraisal (SA): ranks simultaneous crises with life-safety interrupt."""
    authority = resolve_acting_authority(ceo_present=ceo_present, medical_dir_present=medical_dir_present)
    ranked = []
    for idx, item in enumerate(issues, 1):
        u = max(1, min(10, int(item.get("urgency", 5))))
        imp = max(1, min(10, int(item.get("impact", 5))))
        tr = max(1, min(10, int(item.get("trend", 5))))
        life_safety = bool(item.get("life_safety", False))
        raw_score = u * imp * tr
        priority_key = (1 if life_safety else 0, raw_score)
        ranked.append({
            "issue_id": item.get("id", f"SA-{idx:02d}"),
            "title": item.get("title", f"Issue {idx}"),
            "track": item.get("track", "disaster" if life_safety else "management"),
            "life_safety_interrupt": life_safety,
            "urgency": u,
            "impact": imp,
            "trend": tr,
            "kt_sa_score": raw_score,
            "owner_role": item.get("owner", authority["accountable_leader"]),
            "_sort": priority_key,
        })
    ranked.sort(key=lambda x: x["_sort"], reverse=True)
    for rank_no, r in enumerate(ranked, 1):
        r.pop("_sort", None)
        r["priority_rank"] = rank_no
    return {
        "mode": "KT_SITUATION_APPRAISAL",
        "authority": authority,
        "ranked_issues": ranked,
    }


def run_kt_pa(departments: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Kepner-Tregoe Problem Analysis (PA IS / IS NOT Solver — AX-04 & AX-06):
    Separates thriving `IS_NOT` units from bottleneck `IS` units and diagnoses root cause.
    """
    is_units = []
    is_not_units = []
    for d in departments:
        name = str(d.get("name", "Dept"))
        yoy_pct = float(d.get("rev_yoy_pct", 0.0))
        adm_prev = float(d.get("adm_conv_prev_pct", 15.0))
        adm_curr = float(d.get("adm_conv_curr_pct", 15.0))
        referral_conv_pct = d.get("referral_conv_pct")
        adm_delta_rel = ((adm_curr - adm_prev) / max(1.0, adm_prev)) * 100.0

        if yoy_pct <= -10.0 or adm_delta_rel <= -20.0 or (referral_conv_pct is not None and float(referral_conv_pct) < 10.0):
            if adm_delta_rel <= -20.0:
                cause = "표준진료·심사 교육 후 방어적 과소입원 과잉해석(Defensive Overshoot)"
                rx = "AX-06 근거기반 Nudge 입원전환 코칭 및 적정 입원 적응증 프로토콜 복원"
            elif referral_conv_pct is not None and float(referral_conv_pct) < 10.0:
                cause = f"검진 유소견 본과 전환 누수 (전환율 {float(referral_conv_pct):.1f}%)"
                rx = "유소견 당일 본과 1-Click 패스트트랙 및 전담 해피콜 즉시 연결"
            else:
                cause = "외래 초진 슬롯 공실 또는 수술·입원 전환 병목"
                rx = "주간 슬롯 재배치 및 유휴병동 6시간 낮병동 연동"
            is_units.append({
                "unit": name,
                "classification": "IS (실제 병목 타격 대상)",
                "rev_yoy_pct": yoy_pct,
                "adm_conv_delta_pct": round(adm_delta_rel, 1),
                "isolated_root_cause": cause,
                "pinpoint_prescription_M1": rx,
            })
        else:
            is_not_units.append({
                "unit": name,
                "classification": "IS_NOT (건전 순항 보호 대상)",
                "rev_yoy_pct": yoy_pct,
                "adm_conv_delta_pct": round(adm_delta_rel, 1),
                "protection_rule": "AX-04 적용: 일괄 질책·압박 대상에서 완전 제외 및 현행 프로토콜 격려 유지",
            })

    global_hypothesis_refuted = len(is_not_units) > 0 and len(is_units) > 0
    return {
        "mode": "KT_PROBLEM_ANALYSIS_IS_IS_NOT",
        "global_macro_blame_refuted": global_hypothesis_refuted,
        "refutation_logic": (
            "동일한 계절·경제·건보 환경에서도 IS_NOT 센터들은 플러스 성장을 기록 중이므로, "
            "전사적 경기 침체 탓이나 전 부서 일괄 질책(M=0)을 기각하고 IS 병목 부서만 핀포인트 교정(M=1)함."
            if global_hypothesis_refuted
            else "전 부서 동조 변동 패턴 — 거시 계절성 및 공통 운영 스케줄 점검 요망"
        ),
        "IS_bottleneck_units": is_units,
        "IS_NOT_protected_units": is_not_units,
    }


def run_kt_da(
    options: List[Dict[str, Any]],
    weights: Dict[str, float],
    profile: Optional[Dict[str, Any]] = None,
    risk_penalty_factor: float = 0.25,
) -> Dict[str, Any]:
    """
    Kepner-Tregoe Decision Analysis (DA):
      Hard Boolean MUST Gate (patient_safety, legal_pipa_compliance, post_capex_cash >= Bucket1)
      multiplied by normalized WANT weighted sum minus risk penalty.
    """
    prof = profile if profile is not None else load_hospital_profile(use_local_override=False)
    b1_floor = float(prof["bucket1_safety_cash_eok"])
    cur_cash = float(prof["actual_cash_reserve_eok"])

    w_sum = sum(max(0.0, float(v)) for v in weights.values()) or 1.0
    norm_w = {k: max(0.0, float(v)) / w_sum for k, v in weights.items()}

    evaluated = []
    for opt in options:
        name = str(opt.get("name", "Option"))
        musts = opt.get("musts", {})
        capex_eok = float(opt.get("upfront_capex_eok", 0.0))
        post_cash = float(opt.get("post_cash_eok", cur_cash - capex_eok))

        failed_musts = []
        if not bool(musts.get("patient_safety", True)):
            failed_musts.append("환자 생명안전 기준 미달")
        if not bool(musts.get("legal_compliance", True)):
            failed_musts.append("의료법·시설허가 기준 위반")
        if not bool(musts.get("pipa_phi_containment", True)):
            failed_musts.append("개인정보보호법(PIPA)·환자 PHI 원내 격리 위반")
        if post_cash < b1_floor:
            failed_musts.append(f"집행 후 보유현금({post_cash:.1f}억)이 안전운전자금 Bucket-1({b1_floor:.1f}억) 하회")

        g_must = 1 if len(failed_musts) == 0 else 0
        wants = opt.get("wants", {})
        raw_want = sum(norm_w.get(k, 0.0) * float(wants.get(k, 0.0)) for k in norm_w)
        risk_score = float(opt.get("risk_score", 0.0))  # 0..100
        net_score = round(g_must * max(0.0, raw_want - risk_penalty_factor * risk_score), 2)

        evaluated.append({
            "name": name,
            "g_must_gate": g_must,
            "status": "QUALIFIED" if g_must == 1 else "DISQUALIFIED_MUST_FAIL",
            "failed_must_reasons": failed_musts,
            "post_capex_cash_eok": round(post_cash, 2),
            "raw_want_score": round(raw_want, 2),
            "risk_score": round(risk_score, 1),
            "final_da_score": net_score,
        })

    qualified = [x for x in evaluated if x["g_must_gate"] == 1]
    qualified.sort(key=lambda x: x["final_da_score"], reverse=True)
    winner = qualified[0]["name"] if qualified else None

    return {
        "mode": "KT_DECISION_ANALYSIS_MUST_WANT",
        "bucket1_safety_cash_floor_eok": b1_floor,
        "selected_winner_M1": winner,
        "munger_3_basket": "YES" if winner else "NO",
        "evaluated_options": evaluated,
    }


def run_kt_ppa_upgrade(
    added_monthly_fixed_cost_eok: float,
    capex_eok: float,
    m1_m6_added_rev_eok: float,
    m7_m12_added_rev_eok: float,
    current_avg_census: int = 68,
    starting_cash_eok: Optional[float] = None,
    profile: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    General-Hospital Upgrade (`종병승격`) Labor-Scissors J-Curve & KT-PPA Solver (`AX-11`).
    Simulates 12-month cash trajectory against Bucket-1 safety cash floor.
    """
    prof = profile if profile is not None else load_hospital_profile(use_local_override=False)
    cm_rate = 1.0 - float(prof["variable_cost_rate"])
    base_fixed = float(prof["monthly_fixed_cost_eok"])
    base_rev = float(prof["avg_monthly_rev_eok"])
    b1_floor = float(prof["bucket1_safety_cash_eok"])
    b3_cap = float(prof["bucket3_strategic_cash_eok"])
    cash0 = float(starting_cash_eok) if starting_cash_eok is not None else float(prof["actual_cash_reserve_eok"])

    new_fixed = base_fixed + float(added_monthly_fixed_cost_eok)
    new_bep_rev = round(new_fixed / cm_rate, 2)
    base_monthly_net = base_rev * cm_rate - base_fixed

    cash = cash0 - float(capex_eok)
    min_cash = cash
    min_month = 0
    monthly_curve = []
    negative_scissors_months = 0

    for m in range(1, 13):
        add_rev = float(m1_m6_added_rev_eok) if m <= 6 else float(m7_m12_added_rev_eok)
        delta_cm = add_rev * cm_rate - float(added_monthly_fixed_cost_eok)
        if delta_cm < 0:
            negative_scissors_months += 1
        # Conservative crisis test: base operations neutral during transition turbulence
        cash = round(cash + min(0.0, base_monthly_net) + delta_cm, 2)
        if cash < min_cash:
            min_cash = cash
            min_month = m
        monthly_curve.append({"month": m, "incremental_net_cf_eok": round(delta_cm, 2), "projected_cash_eok": cash})

    breaches_bucket1 = min_cash < b1_floor
    census_ready = current_avg_census >= int(prof["operating_beds"] * 0.85)
    capex_within_bucket3 = float(capex_eok) <= b3_cap

    if breaches_bucket1 or not census_ready:
        basket = "NO"
        verdict = "HOLD_PHASED_PREREQUISITES_NOT_MET (즉시 승격 불허 · 선행 병상가동률 및 안전현금 조건 미충족)"
    else:
        basket = "YES"
        verdict = "CONDITIONAL_GO_WITH_PPA_TRIGGERS (단계적 승격 추진 가능)"

    ppa_triggers = [
        {
            "ppa_code": "PPA-UPG-01",
            "risk": f"초기 {negative_scissors_months}개월 인건비 가위효과(고정비 +{added_monthly_fixed_cost_eok:.2f}억 > 증분공헌이익)",
            "trigger_point": f"3개월 이동평균 재원환자 >= {int(prof['operating_beds']*0.85)}병상 선행 달성 전 전문의·간호사 본채용 보류",
            "contingent_action": "채용 시점을 인가 직전 30일로 압축하고 유휴병동 낮병동으로 기초체력 선확보",
        },
        {
            "ppa_code": "PPA-UPG-02",
            "risk": f"CAPEX({capex_eok:.1f}억) 및 운전손실 합산 시 최저 현금 {min_cash:.2f}억(M{min_month})",
            "trigger_point": f"보유현금 {b1_floor + 5.0:.1f}억 근접 시 비필수 시설공사 즉시 슬라이싱(2단계 이연)",
            "contingent_action": f"전략가용자금 Bucket-3({b3_cap:.1f}억) 한도 내에서만 시설투자 집행 및 의료장비 리스 분산",
        },
    ]

    return {
        "mode": "KT_PPA_GENERAL_HOSPITAL_UPGRADE",
        "munger_3_basket": basket,
        "verdict": verdict,
        "metrics": {
            "new_monthly_fixed_cost_eok": round(new_fixed, 2),
            "new_bep_monthly_rev_eok": new_bep_rev,
            "negative_scissors_months": negative_scissors_months,
            "min_projected_cash_eok": round(min_cash, 2),
            "min_cash_month": min_month,
            "bucket1_safety_floor_eok": b1_floor,
            "breaches_bucket1_safety_floor": breaches_bucket1,
            "pre_upgrade_census_ready": census_ready,
            "capex_within_bucket3": capex_within_bucket3,
        },
        "ppa_trigger_plan": ppa_triggers,
        "j_curve_12m": monthly_curve,
    }


def diagnose_hira_billing_crisis(
    monthly_claim_eok: float,
    cut_amount_eok: float,
    repeat_denial_ratio_pct: float,
    appeal_wins: int = 11,
    appeal_trials: int = 20,
) -> Dict[str, Any]:
    """HIRA Claim Denial Feedback & Bayesian Appeal Recovery Engine."""
    claim = max(0.01, float(monthly_claim_eok))
    cut = max(0.0, float(cut_amount_eok))
    cut_rate_pct = round((cut / claim) * 100.0, 2)
    bayes_appeal = bayesian_beta_update(alpha0=5.5, beta0=4.5, successes=appeal_wins, trials=appeal_trials)
    cur_recovery_eok = round(cut * bayes_appeal["posterior_mean"], 3)
    target_recovery_rate = min(0.85, max(bayes_appeal["posterior_mean"], 0.80))
    recoverable_delta_eok = round(cut * (target_recovery_rate - bayes_appeal["posterior_mean"]) + cut * (repeat_denial_ratio_pct / 100.0) * 0.7, 3)

    severity_stage = "BILLING_RED" if (cut_rate_pct >= 1.5 or repeat_denial_ratio_pct >= 35.0) else "BILLING_WATCH"
    return {
        "mode": "HIRA_BILLING_FMEA_DIAGNOSIS",
        "stage": severity_stage,
        "cut_rate_pct": cut_rate_pct,
        "repeat_denial_ratio_pct": round(repeat_denial_ratio_pct, 1),
        "bayesian_appeal_recovery": bayes_appeal,
        "current_expected_recovery_eok": cur_recovery_eok,
        "annualized_recoverable_gain_eok": round(recoverable_delta_eok * 12.0, 2),
        "mandatory_actions_M1": [
            "월별 진료과장 회의 시 과별 반복 삭감 Top 5 코드 실명 피드백 의무화 (FMEA-06)",
            "수술·시술 별도산정 치료재료 일일 바코드 대사 및 청구 전 SAMAS 사전스크리닝 가동 (FMEA-11)",
            "의무기록 의학적 타당성 표준 기재 템플릿 적용으로 이의신청 회수율 80%+ 견인 (FMEA-15)",
        ],
    }


def learn_tacit_rule(
    conn: sqlite3.Connection,
    code: str,
    name: str,
    domain: str,
    symbolic_expr: str,
    principle: str,
    m1_action: str,
    m0_reject: str,
    moc_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Live Self-Evolution Hook: Crystallizes a new Tacit Rule into SQLite & Karpathy LLM-Wiki MOC."""
    conn.execute(
        "INSERT OR REPLACE INTO soul_tacit_axioms VALUES (?,?,?,?,?,?,?)",
        (code, name, domain, symbolic_expr, principle, m1_action, m0_reject),
    )
    conn.commit()
    target_moc = moc_path if moc_path is not None else (SKILL_ROOT / "wiki" / "MOC_Crisis_Governance_Ontology.md")
    if target_moc.exists():
        entry = f"\n- `[[{code}_{name}]]` ({domain}): `{symbolic_expr}` — {principle} (M=1: {m1_action})\n"
        existing = target_moc.read_text(encoding="utf-8")
        if f"[[{code}_" not in existing:
            target_moc.write_text(existing + entry, encoding="utf-8")
    return {"status": "EVOLVED", "code": code, "name": name, "moc_synced": target_moc.exists()}


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Hospital Crisis Governance & Executive Decision Neurosymbolic Deep Twin v2.0")
    ap.add_argument("--profile", type=str, default=None, help="Path to custom hospital_profile.json")
    ap.add_argument("--public-default", action="store_true", help="Ignore local_hospital_profile.json and use public reference profile")
    ap.add_argument("--rebuild-db", action="store_true", help="Force clean re-seed of reference ontology tables")
    ap.add_argument("--status", action="store_true", help="Print ontology table counts and active hospital profile summary")
    ap.add_argument("--diagnose-management", action="store_true", help="Run Management/Occupancy 5-Loop Deep Twin")
    ap.add_argument("--beds", type=int, default=62, help="Current 08:00 occupied beds")
    ap.add_argument("--weekend-discharges", type=int, default=26, help="Expected Fri+Sat discharges")
    ap.add_argument("--planned-admissions", type=int, default=8, help="Planned Fri+Sat admissions")
    ap.add_argument("--day-ward", type=int, default=0, help="Day-ward 6h patients")
    ap.add_argument("--projected-cash-rev", type=float, default=None, help="Projected month-end cash revenue (억원)")
    ap.add_argument("--mtd-cash-rev", type=float, default=None, help="Month-to-date cash revenue (억원)")
    ap.add_argument("--elapsed-days", type=int, default=None, help="Elapsed days in month")
    ap.add_argument("--reported-cash", type=float, default=None, help="Reported cash figure to audit")
    ap.add_argument("--cash-basis", type=str, default="BANK_ACTUAL", choices=["BANK_ACTUAL", "YTD_NET_CF", "UNKNOWN"])
    ap.add_argument("--early-discharge-proposal", type=int, default=0, help="Proposed premature discharges to test AX-03")
    ap.add_argument("--diagnose-disaster", action="store_true", help="Run All-Hazards BIA/FMEA/DA Deep Twin")
    ap.add_argument("--hazard", type=str, default="ransomware_emr", help="Hazard key (ransomware_emr, power_ats_fail, fire, medical_gas, flood, elevator, infection_quarantine, hira_claim_freeze)")
    ap.add_argument("--downtime-hours", type=float, default=None, help="Expected outage duration in hours")
    ap.add_argument("--downtime-days", type=float, default=None, help="Expected outage duration in days")
    ap.add_argument("--ups-min", type=float, default=None, help="Available UPS backup minutes")
    ap.add_argument("--restore-min", type=float, default=None, help="Estimated power/gas restoration minutes")
    ap.add_argument("--isolated-beds", type=int, default=0, help="Quarantined cohort beds")
    ap.add_argument("--ceo-absent", action="store_true", help="Simulate CEO off-site to test AX-07 acting chain")
    ap.add_argument("--kt-ppa-upgrade", action="store_true", help="Run General-Hospital Upgrade Labor-Scissors PPA")
    ap.add_argument("--added-fixed-cost", type=float, default=3.5, help="Added monthly fixed labor/facility cost (억원)")
    ap.add_argument("--upgrade-capex", type=float, default=20.0, help="Upfront upgrade CAPEX (억원)")
    ap.add_argument("--fmea", action="store_true", help="List ranked FMEA RPN & S>=9 modes")
    ap.add_argument("--track", type=str, default="all", choices=["all", "disaster", "management", "billing"])

    args = ap.parse_args(argv)
    prof = load_hospital_profile(
        Path(args.profile) if args.profile else None,
        use_local_override=not args.public_default,
    )
    conn = init_database(DEFAULT_DB_PATH, profile=prof, force_rebuild=args.rebuild_db)

    any_action = any([
        args.status,
        args.diagnose_management,
        args.diagnose_disaster,
        args.kt_ppa_upgrade,
        args.fmea,
        args.rebuild_db,
    ])
    if not any_action:
        args.status = True

    if args.status:
        cur = conn.cursor()
        counts = {}
        for tbl in (
            "soul_tacit_axioms",
            "bia_critical_functions",
            "fmea_hazard_modes",
            "trigger_matrix",
            "raci_governance",
            "seasonal_benchmarks",
            "evolution_history",
            "decision_trace_logs",
        ):
            cur.execute(f"SELECT COUNT(*) FROM {tbl}")
            counts[tbl] = cur.fetchone()[0]
        print(json.dumps({
            "engine_version": ENGINE_VERSION,
            "db_path": str(DEFAULT_DB_PATH.name),
            "active_hospital_profile": prof["hospital_name"],
            "operating_beds": prof["operating_beds"],
            "bep_monthly_rev_eok": prof["bep_monthly_rev_eok"],
            "table_counts": counts,
        }, ensure_ascii=False, indent=2))

    if args.diagnose_management:
        out = diagnose_management_crisis(
            conn,
            beds=args.beds,
            weekend_dis=args.weekend_discharges,
            proj_rev_eok=args.projected_cash_rev,
            reported_cash_eok=args.reported_cash,
            cash_basis=args.cash_basis,
            planned_weekend_adm=args.planned_admissions,
            day_ward_patients=args.day_ward,
            early_discharge_proposal=args.early_discharge_proposal,
            mtd_cash_rev_eok=args.mtd_cash_rev,
            elapsed_days=args.elapsed_days,
            ceo_present=not args.ceo_absent,
            profile=prof,
        )
        print(json.dumps(out, ensure_ascii=False, indent=2))

    if args.diagnose_disaster:
        out = diagnose_disaster_crisis(
            conn,
            hazard=args.hazard,
            downtime_hours=args.downtime_hours,
            downtime_days=args.downtime_days,
            ups_reserve_min=args.ups_min,
            est_restore_min=args.restore_min,
            isolated_ward_beds=args.isolated_beds,
            ceo_present=not args.ceo_absent,
            profile=prof,
        )
        print(json.dumps(out, ensure_ascii=False, indent=2))

    if args.kt_ppa_upgrade:
        out = run_kt_ppa_upgrade(
            added_monthly_fixed_cost_eok=args.added_fixed_cost,
            capex_eok=args.upgrade_capex,
            m1_m6_added_rev_eok=1.2,
            m7_m12_added_rev_eok=4.5,
            current_avg_census=args.beds,
            profile=prof,
        )
        print(json.dumps(out, ensure_ascii=False, indent=2))

    if args.fmea:
        cur = conn.cursor()
        if args.track == "all":
            cur.execute("SELECT code, track, failure_mode, severity, occurrence, detection, rpn, gate_status, mitigation FROM fmea_hazard_modes ORDER BY rpn DESC, severity DESC")
        else:
            cur.execute("SELECT code, track, failure_mode, severity, occurrence, detection, rpn, gate_status, mitigation FROM fmea_hazard_modes WHERE track=? ORDER BY rpn DESC, severity DESC", (args.track,))
        rows = cur.fetchall()
        print(f"=== INTEGRATED FMEA PRIORITY ({args.track.upper()}, {len(rows)} modes) ===")
        for i, r in enumerate(rows, 1):
            print(f"{i:2d}. [{r[0]}|{r[1].upper():10s}] RPN={r[6]:3d} (S{r[3]}×O{r[4]}×D{r[5]}) | {r[7]} | {r[2]} -> {r[8]}")

    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
