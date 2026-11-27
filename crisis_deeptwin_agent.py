#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
crisis_deeptwin_agent.py — Unified Root CLI Entrypoint for Hospital Crisis Deep Twin v2.0
=========================================================================================
Supports full neurosymbolic diagnostics, Kepner-Tregoe 4-process JSON execution,
HIRA claim denial auditing, live tacit rule ingestion, 16-trap benchmarking,
and 5-iteration multi-agent self-evolution verification.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKILL_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import benchmark_crisis_deeptwin as bench
import crisis_deeptwin_engine as eng
import generate_crisis_cockpit as cockpit_gen
import self_evolution_loop as evolver


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Hospital Crisis Governance & Executive Decision Neurosymbolic Deep Twin Agent v2.0"
    )
    ap.add_argument("--benchmark", action="store_true", help="Run 16 Adversarial Hospital Crisis Trap Benchmark Suite")
    ap.add_argument("--self-evolve", action="store_true", help="Execute 5-Iteration Multi-Agent Self-Evolution & Containment Audit")
    ap.add_argument("--build-cockpit", action="store_true", help="Generate interactive HTML Crisis Cockpit")
    ap.add_argument("--export-downloads", action="store_true", help="Copy generated Cockpit HTML to ~/Downloads")
    ap.add_argument("--hira-audit", action="store_true", help="Run HIRA Claim Denial & Bayesian Appeal Recovery Audit")
    ap.add_argument("--monthly-claim", type=float, default=22.0, help="Monthly insurance claim amount (억원)")
    ap.add_argument("--cut-amount", type=float, default=0.38, help="Monthly cut amount (억원)")
    ap.add_argument("--repeat-denial-pct", type=float, default=36.0, help="Repeat denial percentage")
    ap.add_argument("--kt-pa-json", type=str, default=None, help="JSON list of departments for KT-PA IS/IS NOT analysis")
    ap.add_argument("--kt-da-json", type=str, default=None, help="JSON object {'options': [...], 'weights': {...}} for KT-DA")
    ap.add_argument("--learn-rule-json", type=str, default=None, help="JSON object to crystallize a new AX-* rule into SQLite & Wiki")

    known, remaining = ap.parse_known_args(argv)

    if known.benchmark:
        return bench.main()
    if known.self_evolve:
        return evolver.main()
    if known.build_cockpit:
        out = cockpit_gen.build_cockpit(use_local_override=True, export_downloads=known.export_downloads)
        print(json.dumps({"status": "COCKPIT_BUILT", "path": str(out)}, ensure_ascii=False, indent=2))
        return 0
    if known.hira_audit:
        res = eng.diagnose_hira_billing_crisis(
            monthly_claim_eok=known.monthly_claim,
            cut_amount_eok=known.cut_amount,
            repeat_denial_ratio_pct=known.repeat_denial_pct,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if known.kt_pa_json:
        depts = json.loads(known.kt_pa_json)
        print(json.dumps(eng.run_kt_pa(depts), ensure_ascii=False, indent=2))
        return 0
    if known.kt_da_json:
        payload = json.loads(known.kt_da_json)
        prof = eng.load_hospital_profile()
        print(json.dumps(eng.run_kt_da(payload["options"], payload["weights"], profile=prof), ensure_ascii=False, indent=2))
        return 0
    if known.learn_rule_json:
        r = json.loads(known.learn_rule_json)
        prof = eng.load_hospital_profile()
        conn = eng.init_database(eng.DEFAULT_DB_PATH, profile=prof)
        out = eng.learn_tacit_rule(
            conn,
            code=r["code"],
            name=r["name"],
            domain=r.get("domain", "Governance"),
            symbolic_expr=r["symbolic_expr"],
            principle=r["principle"],
            m1_action=r["m1_action"],
            m0_reject=r["m0_reject"],
        )
        conn.close()
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    return eng.main(remaining)


if __name__ == "__main__":
    raise SystemExit(main())
