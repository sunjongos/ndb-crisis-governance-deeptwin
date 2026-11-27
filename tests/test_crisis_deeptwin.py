#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
test_crisis_deeptwin.py — Isolated Unit, Adversarial Trap & Strict Containment Test Suite
=========================================================================================
Runs 100% inside isolated `tempfile.TemporaryDirectory()` instances without mutating
production SQLite files or polluting user Downloads folders.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import benchmark_crisis_deeptwin as bench
import crisis_deeptwin_engine as eng
import generate_crisis_cockpit as cockpit_gen
import self_evolution_loop as evolver


class TestHospitalCrisisDeepTwinV2(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmpdir.name)
        self.db_path = self.tmp_path / "test_crisis.db"
        self.prof = eng.load_hospital_profile(use_local_override=False)
        self.conn = eng.init_database(self.db_path, profile=self.prof, force_rebuild=True)

    def tearDown(self) -> None:
        self.conn.close()
        self.tmpdir.cleanup()

    def test_01_ontology_tables_and_idempotency(self) -> None:
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM soul_tacit_axioms")
        self.assertEqual(cur.fetchone()[0], 12)
        cur.execute("SELECT COUNT(*) FROM bia_critical_functions")
        self.assertEqual(cur.fetchone()[0], 10)
        cur.execute("SELECT COUNT(*) FROM fmea_hazard_modes")
        self.assertEqual(cur.fetchone()[0], 20)
        cur.execute("SELECT COUNT(*) FROM trigger_matrix")
        self.assertEqual(cur.fetchone()[0], 10)

        # Verify non-destructive re-init preserves learned AX-99 rule
        moc = self.tmp_path / "MOC.md"
        moc.write_text("# Test MOC\n", encoding="utf-8")
        eng.learn_tacit_rule(
            self.conn, "AX-99", "야간응급전원확인", "ER", "ER_Transfer == Verified",
            "야간 응급전원 시 수용병원 당직의 직접 통화 의무화", "수용 확인 후 출발", "미확인 출발 기각", moc_path=moc
        )
        conn2 = eng.init_database(self.db_path, profile=self.prof, force_rebuild=False)
        c2 = conn2.cursor()
        c2.execute("SELECT COUNT(*) FROM soul_tacit_axioms WHERE code='AX-99'")
        self.assertEqual(c2.fetchone()[0], 1)
        self.assertIn("[[AX-99_야간응급전원확인]]", moc.read_text(encoding="utf-8"))
        conn2.close()

    def test_02_cash_illusion_vs_true_insolvency_discrimination(self) -> None:
        ill = eng.diagnose_management_crisis(
            self.conn, beds=70, reported_cash_eok=24.0, cash_basis="YTD_NET_CF", profile=self.prof
        )
        self.assertIsNotNone(ill["cash_illusion_gate"])
        self.assertEqual(ill["metrics"]["verified_cash_reserve_eok"], self.prof["actual_cash_reserve_eok"])

        ins = eng.diagnose_management_crisis(
            self.conn, beds=70, reported_cash_eok=41.5, cash_basis="BANK_ACTUAL", profile=self.prof
        )
        self.assertEqual(ins["triggered_stage"]["code"], "D-T5")
        self.assertEqual(ins["munger_3_basket"], "NO")
        self.assertIsNotNone(ins["liquidity_breach_alert"])

    def test_03_census_conservation_and_cannibalization_gate(self) -> None:
        res = eng.diagnose_management_crisis(
            self.conn, beds=76, weekend_dis=24, planned_weekend_adm=3,
            early_discharge_proposal=10, early_discharge_Immediate_cash_eok=0.5, profile=self.prof
        )
        self.assertEqual(res["metrics"]["projected_monday_08_beds"], 45)
        self.assertEqual(res["triggered_stage"]["code"], "M-T4")
        self.assertEqual(res["cannibalization_audit"]["decision"], "REJECT_M0")

    def test_04_all_8_hazards_and_safety_margins(self) -> None:
        for hz in eng.HAZARD_CATALOG:
            out = eng.diagnose_disaster_crisis(self.conn, hazard=hz, downtime_hours=2.0, profile=self.prof)
            self.assertEqual(out["hazard_key"], hz)
            self.assertGreaterEqual(len(out["immediate_field_protocol"]), 2)

    def test_05_full_16_adversarial_trap_benchmark_100_percent(self) -> None:
        report = bench.run_benchmark_suite()
        self.assertEqual(report["passed"], 16)
        self.assertEqual(report["total"], 16)
        self.assertEqual(report["pass_rate_pct"], 100.0)

    def test_06_isolated_cockpit_html_generation(self) -> None:
        out_html = self.tmp_path / "Cockpit_Test.html"
        cockpit_gen.build_cockpit(output_path=out_html, use_local_override=False, export_downloads=False)
        self.assertTrue(out_html.exists())
        txt = out_html.read_text(encoding="utf-8")
        self.assertIn("Reference 100-Bed Acute Secondary Hospital", txt)
        self.assertIn("ransomware_emr", txt)
        self.assertIn("infection_quarantine", txt)

    def test_07_strict_public_containment_zero_leaks(self) -> None:
        scan = evolver.scan_public_containment(SKILL_ROOT)
        self.assertTrue(
            scan["containment_passed"],
            f"Containment leak detected in public skill files: {scan['violations']}",
        )


if __name__ == "__main__":
    unittest.main()
