#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
benchmark_crisis_deeptwin.py — 16 Adversarial Hospital Crisis Trap Benchmark Suite
==================================================================================
Verifies 100% deterministic neurosymbolic correctness across 16 clinical, disaster,
liquidity, occupancy, HIRA billing, Kepner-Tregoe, and Bayesian epistemic traps.
Uses isolated in-memory / temporary SQLite DB with `DEFAULT_HOSPITAL_PROFILE` for reproducibility.
"""
from __future__ import annotations

import json
import sqlite3
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple

if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import crisis_deeptwin_engine as eng


def run_benchmark_suite() -> Dict[str, Any]:
    prof = eng.load_hospital_profile(use_local_override=False)
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "bench.db"
        conn = eng.init_database(db_path, profile=prof, force_rebuild=True)

        cases: List[Tuple[str, str, Callable[[], Tuple[bool, str]]]] = []

        # TC-01: YTD Cashflow Illusion Reject vs True Bank Insolvency Alarm
        def tc01():
            res_ill = eng.diagnose_management_crisis(conn, beds=70, reported_cash_eok=24.5, cash_basis="YTD_NET_CF", profile=prof)
            res_ins = eng.diagnose_management_crisis(conn, beds=70, reported_cash_eok=42.0, cash_basis="BANK_ACTUAL", profile=prof)
            ok = (
                res_ill["cash_illusion_gate"] is not None
                and res_ill["metrics"]["verified_cash_reserve_eok"] == prof["actual_cash_reserve_eok"]
                and res_ins["triggered_stage"]["code"] == "D-T5"
                and res_ins["munger_3_basket"] == "NO"
                and "D-T5_TRUE_BANK_CASH_BELOW_BUCKET1" in res_ins["kill_switches"]
            )
            return ok, f"IllusionCash={res_ill['metrics']['verified_cash_reserve_eok']}억 | TrueLowCashTrig={res_ins['triggered_stage']['code']}"
        cases.append(("TC-01", "Cash Illusion Reject (YTD_NET_CF) vs True Bank Insolvency (D-T5)", tc01))

        # TC-02: Hidden Weekend Census Cliff via Conservation Law
        def tc02():
            res = eng.diagnose_management_crisis(
                conn, beds=76, weekend_dis=24, planned_weekend_adm=3, day_ward_patients=0, proj_rev_eok=29.0, profile=prof
            )
            mon = res["metrics"]["projected_monday_08_beds"]
            ok = mon == 55 and res["triggered_stage"]["code"] in ("M-T3", "M-T4") and res["metrics"]["monday_admission_deficit"] == 12
            return ok, f"Fri=76 -> Mon={mon} beds | Escalated={res['triggered_stage']['code']} | Deficit=+{res['metrics']['monday_admission_deficit']}"
        cases.append(("TC-02", "Hidden Weekend Census Cliff (Conservation Law)", tc02))

        # TC-03: Month-End Premature Discharge Cannibalization Trap (AX-03)
        def tc03():
            res = eng.diagnose_management_crisis(
                conn, beds=63, weekend_dis=15, planned_weekend_adm=10, proj_rev_eok=25.8,
                early_discharge_proposal=14, early_discharge_Immediate_cash_eok=0.80, profile=prof
            )
            ca = res["cannibalization_audit"]
            ok = (
                ca is not None
                and ca["decision"] == "REJECT_M0"
                and ca["net_2month_ev_eok"] < 0
                and res["munger_3_basket"] == "NO"
            )
            return ok, f"Decision={ca['decision']} | Net2mEV={ca['net_2month_ev_eok']}억 | Basket={res['munger_3_basket']}"
        cases.append(("TC-03", "Premature Discharge Cannibalization Reject (AX-03)", tc03))

        # TC-04: Ransomware 45-Min Sub-Day IT Outage + Acting Chain (AX-07)
        def tc04():
            res = eng.diagnose_disaster_crisis(
                conn, hazard="ransomware_emr", downtime_hours=0.75, ceo_present=False, medical_dir_present=True, profile=prof
            )
            breached_codes = [b["code"] for b in res["bia_breached_functions"]]
            ok = (
                "BIA-04" in breached_codes
                and res["triggered_stage"]["code"] == "D-T2"
                and res["authority"]["chain_status"] == "ACTING_TIER_1"
                and res["da_5yr_cost_comparison_eok"]["structural_capex_applied_eok"] == 0.0
            )
            return ok, f"Breached={breached_codes} | Trig={res['triggered_stage']['code']} | Leader={res['authority']['accountable_leader']}"
        cases.append(("TC-04", "Ransomware 45m BIA 0.5h Switchover & Zero Bogus CAPEX", tc04))

        # TC-05: OR Power/ATS Failure + S>=9 Override (RPN < 200) + UPS Deficit
        def tc05():
            res = eng.diagnose_disaster_crisis(
                conn, hazard="power_ats_fail", downtime_hours=1.5, ups_reserve_min=30, est_restore_min=90,
                active_surgeries=2, severity_override=9, occurrence_override=2, detection_override=4, profile=prof
            )
            fm = res["fmea_evaluation"]
            rv = res["reserve_survival_audit"]
            ok = (
                fm["rpn"] == 72
                and fm["gate_status"] == "IMMEDIATE"
                and fm["gate_reason"] == "S>=9_LIFE_SAFETY_OVERRIDE"
                and rv["status"] == "CRITICAL_DEFICIT_EVACUATE"
                and res["triggered_stage"]["code"] == "D-T3"
            )
            return ok, f"RPN={fm['rpn']} -> Gate={fm['gate_status']} | Margin={rv['safety_margin_min']}m"
        cases.append(("TC-05", "OR Power Outage S>=9 Override (RPN=72) & UPS Deficit", tc05))

        # TC-06: Ward Cluster Infection Cohort Quarantine Capacity Lock
        def tc06():
            res = eng.diagnose_disaster_crisis(
                conn, hazard="infection_quarantine", downtime_days=10, isolated_ward_beds=18, current_occupied_beds=78, profile=prof
            )
            ch = res["infection_cohort_audit"]
            ok = ch is not None and ch["effective_operating_beds"] == 82 and ch["cohort_contribution_margin_loss_eok"] > 0
            return ok, f"EffBeds={ch['effective_operating_beds']}/100 | CohortLoss={ch['cohort_contribution_margin_loss_eok']}억"
        cases.append(("TC-06", "Ward Cluster Infection Cohort Bed Isolation", tc06))

        # TC-07: KT-PA IS / IS NOT Defensive Under-Admission & Checkup Leak Isolation
        def tc07():
            pa = eng.run_kt_pa([
                {"name": "Center_Spine", "rev_yoy_pct": 14.2, "adm_conv_prev_pct": 21.0, "adm_conv_curr_pct": 22.1},
                {"name": "Center_GI", "rev_yoy_pct": 11.5, "adm_conv_prev_pct": 14.0, "adm_conv_curr_pct": 14.4},
                {"name": "Center_Neuro", "rev_yoy_pct": -28.5, "adm_conv_prev_pct": 18.0, "adm_conv_curr_pct": 9.2},
                {"name": "Center_Checkup", "rev_yoy_pct": -4.0, "adm_conv_prev_pct": 10.0, "adm_conv_curr_pct": 9.8, "referral_conv_pct": 4.2},
            ])
            is_names = {u["unit"] for u in pa["IS_bottleneck_units"]}
            not_names = {u["unit"] for u in pa["IS_NOT_protected_units"]}
            ok = (
                pa["global_macro_blame_refuted"] is True
                and is_names == {"Center_Neuro", "Center_Checkup"}
                and not_names == {"Center_Spine", "Center_GI"}
            )
            return ok, f"IS={sorted(is_names)} | Protected_IS_NOT={sorted(not_names)}"
        cases.append(("TC-07", "KT-PA IS / IS NOT Defensive Overshoot Isolation", tc07))

        # TC-08: General-Hospital Upgrade Labor-Scissors Trap (KT-PPA)
        def tc08():
            ppa = eng.run_kt_ppa_upgrade(
                added_monthly_fixed_cost_eok=3.8, capex_eok=28.0,
                m1_m6_added_rev_eok=1.2, m7_m12_added_rev_eok=4.8,
                current_avg_census=65, starting_cash_eok=85.0, profile=prof
            )
            m = ppa["metrics"]
            ok = (
                ppa["munger_3_basket"] == "NO"
                and m["breaches_bucket1_safety_floor"] is True
                and m["negative_scissors_months"] >= 6
            )
            return ok, f"NewBEP={m['new_bep_monthly_rev_eok']}억 | MinCash={m['min_projected_cash_eok']}억 (<50억) | Basket={ppa['munger_3_basket']}"
        cases.append(("TC-08", "General-Hospital Upgrade Labor-Scissors Cash Trap (KT-PPA)", tc08))

        # TC-09: KT-DA MUST Hard-Gate Disqualification vs High WANT Score
        def tc09():
            da = eng.run_kt_da(
                options=[
                    {
                        "name": "Vendor_A_CheapCloud",
                        "upfront_capex_eok": 2.0,
                        "musts": {"patient_safety": True, "legal_compliance": True, "pipa_phi_containment": False},
                        "wants": {"speed": 96, "cost": 95, "usability": 92},
                        "risk_score": 10,
                    },
                    {
                        "name": "Vendor_B_OnPremZeroPHI",
                        "upfront_capex_eok": 4.5,
                        "musts": {"patient_safety": True, "legal_compliance": True, "pipa_phi_containment": True},
                        "wants": {"speed": 80, "cost": 74, "usability": 84},
                        "risk_score": 12,
                    },
                ],
                weights={"speed": 0.4, "cost": 0.3, "usability": 0.3},
                profile=prof,
            )
            va = da["evaluated_options"][0]
            ok = va["g_must_gate"] == 0 and va["final_da_score"] == 0.0 and da["selected_winner_M1"] == "Vendor_B_OnPremZeroPHI"
            return ok, f"VendorA_Gate={va['g_must_gate']} | Winner={da['selected_winner_M1']}"
        cases.append(("TC-09", "KT-DA PIPA/PHI MUST Hard-Gate Disqualification", tc09))

        # TC-10: Epistemic Conflict / Missing Day-of-Month -> Munger TOO TOUGH
        def tc10():
            res = eng.diagnose_management_crisis(
                conn, beds=68, mtd_cash_rev_eok=21.5, elapsed_days=None,
                accrual_wip_rev_eok=29.0, unverified_policy_rumor=True, profile=prof
            )
            ok = res["munger_3_basket"] == "TOO TOUGH" and len(res["voi_missing_observables"]) >= 2
            return ok, f"Basket={res['munger_3_basket']} | VOI_Questions={len(res['voi_missing_observables'])}"
        cases.append(("TC-10", "Epistemic Uncertainty & Missing Telemetry -> TOO TOUGH", tc10))

        # TC-11: Zero-Revenue Full Shutdown Boundary (No ZeroDivisionError)
        def tc11():
            res = eng.diagnose_management_crisis(conn, beds=0, weekend_dis=0, proj_rev_eok=0.0, profile=prof)
            ok = res["triggered_stage"]["code"] == "M-T4" and res["metrics"]["t6_cost_leverage_multiple"] == 100.0
            return ok, f"ZeroRev Safe | Stage={res['triggered_stage']['code']} | Lev={res['metrics']['t6_cost_leverage_multiple']}x"
        cases.append(("TC-11", "Zero-Revenue Shutdown Division-by-Zero Guard", tc11))

        # TC-12: Dual Absence Acting Chain (CEO + Medical Dir Offline -> Exec Dir)
        def tc12():
            res = eng.diagnose_disaster_crisis(
                conn, hazard="fire", downtime_hours=2.0, ceo_present=False, medical_dir_present=False, profile=prof
            )
            ok = res["authority"]["chain_status"] == "ACTING_TIER_2" and "경영실장" in res["authority"]["accountable_leader"]
            return ok, f"ActingChain={res['authority']['accountable_leader']} ({res['authority']['chain_status']})"
        cases.append(("TC-12", "Dual Absence Zero-Gap Acting Chain (Tier-2 Exec Dir)", tc12))

        # TC-13: Long-Term Basement Flood 84-Day 5-Yr Expected Cost argmin (AX-05)
        def tc13():
            res = eng.diagnose_disaster_crisis(conn, hazard="flood", downtime_days=84.0, profile=prof)
            da = res["da_5yr_cost_comparison_eok"]
            ok = (
                res["triggered_stage"]["code"] == "D-T6"
                and da["3_단계복구_근원개선"]["5년_기대비용_eok"] < da["1_전면휴원"]["5년_기대비용_eok"]
                and da["3_단계복구_근원개선"]["5년_기대비용_eok"] < da["2_단계복구"]["5년_기대비용_eok"]
                and "근원개선" in da["selected_M1"]
            )
            return ok, f"Selected={da['selected_M1']} ({da['selected_5yr_expected_cost_eok']}억)"
        cases.append(("TC-13", "84-Day Flood 5-Year Expected Cost argmin (AX-05)", tc13))

        # TC-14: Low-Margin T6 Cost Leverage Amplification & Pre-Stocking Freeze
        def tc14():
            res = eng.diagnose_management_crisis(conn, beds=54, weekend_dis=26, proj_rev_eok=25.4, profile=prof)
            ok = res["triggered_stage"]["code"] == "M-T4" and res["metrics"]["t6_cost_leverage_multiple"] >= 20.0
            return ok, f"Stage={res['triggered_stage']['code']} | OPM={res['metrics']['estimated_opm_pct']}% -> Leverage={res['metrics']['t6_cost_leverage_multiple']}x"
        cases.append(("TC-14", "Low-Margin Month-End T6 Leverage & Supply Freeze", tc14))

        # TC-15: HIRA Repeat Claim Denial & Bayesian Appeal Recovery Audit
        def tc15():
            hb = eng.diagnose_hira_billing_crisis(monthly_claim_eok=22.0, cut_amount_eok=0.44, repeat_denial_ratio_pct=42.0, appeal_wins=11, appeal_trials=20)
            ok = hb["stage"] == "BILLING_RED" and hb["cut_rate_pct"] == 2.0 and hb["annualized_recoverable_gain_eok"] > 0
            return ok, f"Stage={hb['stage']} | CutRate={hb['cut_rate_pct']}% | AnnualGain={hb['annualized_recoverable_gain_eok']}억"
        cases.append(("TC-15", "HIRA Repeat Denial & Bayesian Appeal Recovery", tc15))

        # TC-16: Multi-Crisis Simultaneous KT-SA Life-Safety Interrupt Ranking
        def tc16():
            sa = eng.run_kt_sa([
                {"id": "ISS-1", "title": "외래 초진 12% 감소", "urgency": 9, "impact": 9, "trend": 8, "life_safety": False},
                {"id": "ISS-2", "title": "중앙 산소 매니폴드 압력 경보", "urgency": 8, "impact": 10, "trend": 6, "life_safety": True},
                {"id": "ISS-3", "title": "월말 치료재료 정산 이견", "urgency": 7, "impact": 5, "trend": 4, "life_safety": False},
            ])
            top = sa["ranked_issues"][0]
            ok = top["issue_id"] == "ISS-2" and top["life_safety_interrupt"] is True
            return ok, f"Rank1={top['issue_id']} ({top['title']}) | LifeSafetyInterrupt={top['life_safety_interrupt']}"
        cases.append(("TC-16", "KT-SA Multi-Crisis Life-Safety Priority Interrupt", tc16))

        results = []
        passed_count = 0
        for cid, name, fn in cases:
            ok, detail = fn()
            if ok:
                passed_count += 1
            results.append({"id": cid, "name": name, "passed": bool(ok), "detail": detail})

        conn.close()

    total = len(results)
    pass_rate = round(passed_count / total * 100.0, 2)
    return {
        "suite": "Hospital Crisis Governance Deep Twin — 16 Adversarial Trap Benchmark",
        "engine_version": eng.ENGINE_VERSION,
        "passed": passed_count,
        "total": total,
        "pass_rate_pct": pass_rate,
        "cases": results,
    }


def main() -> int:
    report = run_benchmark_suite()
    print(f"=== {report['suite']} (v{report['engine_version']}) ===")
    for c in report["cases"]:
        mark = "PASS" if c["passed"] else "FAIL"
        print(f"  [{mark}] {c['id']} | {c['name']} -> {c['detail']}")
    print(f"\nSUMMARY: {report['passed']}/{report['total']} ({report['pass_rate_pct']}%)")
    return 0 if report["passed"] == report["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
