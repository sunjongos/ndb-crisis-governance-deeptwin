#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
crisis_cockpit_local_app.py — 1-Click Zero-PHI Local Web Server (`ThreadingHTTPServer`)
=======================================================================================
Serves the interactive Crisis Deep Twin Cockpit UI on `http://127.0.0.1:8765` and exposes
live neurosymbolic JSON API endpoints (`/api/management`, `/api/disaster`, `/api/kt-pa`,
`/api/kt-da`, `/api/kt-ppa`, `/api/evolve`) backed by the local SQLite ontology engine.
Zero external dependencies (Python 3.10+ stdlib only).
"""
from __future__ import annotations

import argparse
import json
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import crisis_deeptwin_engine as eng
import generate_crisis_cockpit as cockpit_gen


class CrisisCockpitHandler(BaseHTTPRequestHandler):
    use_local_profile: bool = True

    def _send_json(self, payload: Dict[str, Any], status: int = 200) -> None:
        raw = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            html_path = cockpit_gen.DEFAULT_TEMPLATE_OUT
            if not html_path.exists():
                cockpit_gen.build_cockpit(use_local_override=self.use_local_profile)
            body = html_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/api/health":
            prof = eng.load_hospital_profile(use_local_override=self.use_local_profile)
            self._send_json({"status": "OK", "version": eng.ENGINE_VERSION, "hospital": prof["hospital_name"]})
            return
        self._send_json({"error": "Not found"}, status=404)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        prof = eng.load_hospital_profile(use_local_override=self.use_local_profile)
        conn = eng.init_database(eng.DEFAULT_DB_PATH, profile=prof)
        try:
            if self.path == "/api/management":
                res = eng.diagnose_management_crisis(
                    conn,
                    beds=int(body.get("beds", 62)),
                    weekend_dis=int(body.get("weekend_dis", 24)),
                    proj_rev_eok=body.get("proj_rev_eok"),
                    reported_cash_eok=body.get("reported_cash_eok"),
                    cash_basis=str(body.get("cash_basis", "BANK_ACTUAL")),
                    planned_weekend_adm=int(body.get("planned_weekend_adm", 8)),
                    early_discharge_proposal=int(body.get("early_discharge_proposal", 0)),
                    profile=prof,
                )
                self._send_json(res)
            elif self.path == "/api/disaster":
                res = eng.diagnose_disaster_crisis(
                    conn,
                    hazard=str(body.get("hazard", "ransomware_emr")),
                    downtime_hours=body.get("downtime_hours"),
                    downtime_days=body.get("downtime_days"),
                    ups_reserve_min=body.get("ups_reserve_min"),
                    est_restore_min=body.get("est_restore_min"),
                    isolated_ward_beds=int(body.get("isolated_ward_beds", 0)),
                    ceo_present=bool(body.get("ceo_present", True)),
                    profile=prof,
                )
                self._send_json(res)
            elif self.path == "/api/kt-ppa":
                res = eng.run_kt_ppa_upgrade(
                    added_monthly_fixed_cost_eok=float(body.get("added_monthly_fixed_cost_eok", 3.5)),
                    capex_eok=float(body.get("capex_eok", 20.0)),
                    m1_m6_added_rev_eok=float(body.get("m1_m6_added_rev_eok", 1.2)),
                    m7_m12_added_rev_eok=float(body.get("m7_m12_added_rev_eok", 4.5)),
                    current_avg_census=int(body.get("current_avg_census", 70)),
                    profile=prof,
                )
                self._send_json(res)
            elif self.path == "/api/evolve":
                res = eng.learn_tacit_rule(
                    conn,
                    code=str(body["code"]),
                    name=str(body["name"]),
                    domain=str(body.get("domain", "Custom")),
                    symbolic_expr=str(body.get("symbolic_expr", "Custom_Rule == True")),
                    principle=str(body["principle"]),
                    m1_action=str(body["m1_action"]),
                    m0_reject=str(body.get("m0_reject", "Unverified ad-hoc override")),
                )
                self._send_json(res)
            else:
                self._send_json({"error": f"Unknown endpoint {self.path}"}, status=404)
        finally:
            conn.close()

    def log_message(self, fmt: str, *args: Any) -> None:
        return


def main() -> int:
    ap = argparse.ArgumentParser(description="Launch 1-Click Local Crisis Governance Deep Twin Web App")
    ap.add_argument("--host", type=str, default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--public-default", action="store_true")
    args = ap.parse_args()

    CrisisCockpitHandler.use_local_profile = not args.public_default
    cockpit_gen.build_cockpit(use_local_override=not args.public_default)
    server = ThreadingHTTPServer((args.host, args.port), CrisisCockpitHandler)
    url = f"http://{args.host}:{args.port}/"
    print(f"Crisis Deep Twin Cockpit running on {url} (Zero-PHI Local Containment)")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
