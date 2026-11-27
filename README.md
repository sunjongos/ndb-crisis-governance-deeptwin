# 🛡️🧠 Hospital Crisis Governance & Executive Decision Deep Twin (`v2.0.0`)

[![Version](https://img.shields.io/badge/Release-v2.0.0-0EA5E9?style=for-the-badge)](SKILL.md)
[![Architecture](https://img.shields.io/badge/Cognitive_Core-Neurosymbolic_Deep_Twin-8B5CF6?style=for-the-badge)](references/crisis_tacit_constitution.md)
[![Trap Benchmark](https://img.shields.io/badge/Crisis_Trap_Benchmark-16%2F16_(100%25)-10B981?style=for-the-badge)](scripts/benchmark_crisis_deeptwin.py)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero_(Python_3.10%2B_Stdlib)-F59E0B?style=for-the-badge)](requirements.txt)
[![Containment](https://img.shields.io/badge/Privacy_&_Secrets-Zero_PHI_Strict_Containment-EF4444?style=for-the-badge)](scripts/self_evolution_loop.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-334155?style=for-the-badge)](LICENSE)

> **Deterministic Symbolic Physics + Bayesian Epistemic Calibration + Executive Tacit Axioms for Acute Hospital Crisis Governance.**
> Unifies **All-Hazards Physical/IT/Infection Continuity (BIA · FMEA · RACI)** and **Hospital Financial/Occupancy/Claim Governance (Census Conservation · Cash-vs-Accrual Decoupling · Kepner-Tregoe 4-Process · Charlie Munger 3-Basket)** in a zero-dependency portable skill container.

---

## 🌟 Why This Skill Exists

Conventional LLM prompts fail dangerously during hospital crises due to **six recurring failure modes**:
1. **Cashflow Accounting Illusion (`AX-02`)**: Confusing year-to-date net cashflow (`YTD_NET_CF`) with actual bank reserves—or conversely, dismissing genuine liquidity depletion below the 2-month operating floor (`Bucket-1`).
2. **Static Occupancy Blindness (`AX-09`)**: Seeing 76% Friday morning bed occupancy as "normal" while missing 24 scheduled Friday–Saturday discharges that crash Monday 08:00 census into the red zone.
3. **Premature-Discharge Cannibalization (`AX-03`)**: Pushing early discharges at month-end to pad current-month cash collections, destroying next month's base census right before a seasonal peak.
4. **Post-Audit Defensive Overshoot (`AX-04` / `AX-06`)**: Blaming all clinical departments uniformly when revenue dips, instead of isolating `IS` units suffering from post-guideline defensive under-admission while protecting record-performing `IS NOT` centers.
5. **Hazard-Blind Disaster Math (`AX-05` / `AX-10`)**: Applying heavy facility reconstruction CAPEX to a 45-minute EMR ransomware outage, or ignoring `Severity ≥ 9` surgical UPS / medical oxygen depletion margins because `RPN < 200`.
6. **General-Hospital Upgrade Scissors Trap (`AX-11`)**: Hiring specialist/nursing staff upfront (immediate fixed-cost jump) while tier-upgrade revenue lags by 6–12 months, breaching the safety cash floor.

`ndb_crisis_governance_deeptwin` eliminates all six failure modes through **deterministic symbolic solvers**, **conjugate Bayesian uncertainty bounds**, and a **5-iteration Multi-Agent Self-Evolution verification harness**.

---

## 🏛️ System Architecture (Memory ✖️ Soul ✖️ 5-Loop Prefrontal Harness)

```mermaid
flowchart TB
    subgraph Input ["🚨 Multi-Modal Hospital Telemetry & Proposals"]
        I1["Ward Census & Weekend Discharge Schedule"]
        I2["Cash-Basis vs Accrual Revenue & Bank Reserves"]
        I3["8 All-Hazards Alerts (Fire · Power · Ransomware · O₂ · Flood · Infection)"]
        I4["Vendor Selection (DA) & Hospital Tier Upgrade Plans (PPA)"]
    end

    subgraph Harness ["🛡️ 5-Loop Prefrontal Neurosymbolic Harness"]
        L1["1. Binary Decoupling (M=1 Preserve / M=0 Reject)"]
        L2["2. Pre-Mortem Kill Switch (S≥9 Override · MUST=0 · Cash < Bucket-1)"]
        L3["3. Lollapalooza 6-Bias Scanner (Cash Illusion · Cannibalization · Defensive Overshoot)"]
        L4["4. Dialectical Aufheben & Charlie Munger 3-Basket (YES / NO / TOO TOUGH + VOI)"]
        L5["5. Conjugate Bayesian Posterior (90% CI) & Zero-Gap RACI Command"]
        L1 --> L2 --> L3 --> L4 --> L5
    end

    subgraph Core ["🧠 Dual-Core SQLite WAL Ontology (0-Dependency)"]
        M["Memory Layer<br/>• 10 BIA Functions (MAO 0h~72h)<br/>• 20 FMEA Modes (Disaster/Mgmt/Billing)<br/>• 10 Dual Triggers (D-T1~T6, M-T1~T4)<br/>• 10 RACI Rows + 4-Yr Seasonality"]
        S["Soul Layer<br/>• 12 Symbolic Axioms (AX-01 ~ AX-12)<br/>• Kepner-Tregoe 4-Engine (SA·PA·PPA·DA)<br/>• Live Self-Evolve Hook (learn_tacit_rule)"]
    end

    Input --> Harness
    Harness <--> Core
    Harness --> Out["⚡ Auditable JSON + JEV 3-Sec Executive Brief + Interactive HTML Cockpit"]
```

---

## 📐 Mathematical & Symbolic Formulations

| Domain | Symbolic Law / Equation | Guardrail Behavior |
|---|---|---|
| **Census Conservation (`AX-09`)** | $N_{\text{stay}}(\text{Mon}) = N_{\text{stay}}(\text{Fri}) + N_{\text{adm}} + 0.5 N_{\text{day}} - N_{\text{dis}} - N_{\text{early}}$ | Pre-emptively fires `M-T2`/`M-T3` on Thursday 14:00 when Monday census is projected to breach floor. |
| **Cannibalization Gate (`AX-03`)** | $\Delta\text{EV}_{2\text{m}} = \Delta R_{\text{now}} - N_{\text{early}}\cdot \bar{r}_{\text{bed}}\cdot(1+g_{\text{surge}})$ | Hard-rejects (`M=0`, `Basket=NO`) premature discharges when $\Delta\text{EV}_{2\text{m}} < 0$; enforces interim billing (`중간수납`). |
| **Liquidity Discrimination (`AX-02`)** | `Basis == YTD_NET_CF` $\implies$ Reject Illusion; `BANK_ACTUAL < Bucket1` $\implies$ `D-T5` | Separates accounting statement artifacts from genuine bank insolvency without masking true cash crises. |
| **Life-Safety Override (`AX-10`)** | $\text{Gate} = \text{IMMEDIATE} \iff \text{RPN} \ge 200 \lor S \ge 9$; $M_{\text{surv}} = T_{\text{UPS/O}_2} - T_{\text{restore}}$ | Forces immediate OR halt & ICU evacuation when $S \ge 9$ and $M_{\text{surv}} < 0$, regardless of low occurrence $O$. |
| **5-Yr Disaster DA (`AX-05`)** | $L_{\text{CM}}(\Delta t) = R_d(1-\mu)(1-r_{\text{var}})\Delta t$; $a^* = \arg\min_a \mathbb{E}[C_{5\text{yr}}(a)]$ | Deducts saved variable costs ($r_{\text{var}}$) and selects true `argmin` across closure, staged, and root-fix CAPEX. |
| **KT-DA Hard Gate** | $\text{Score}(a) = \big(\prod_m \mathbb{I}_{\text{MUST},m}(a)\big)\cdot\max(0, \sum_j w_j s_{a,j} - \rho R_a)$ | Any violation of patient safety, medical law, PIPA/PHI privacy, or `Bucket-1` cash floor yields `Score = 0`. |
| **Bayesian Epistemic Gate (`AX-12`)** | $\mu_{\text{post}} = \sigma_{\text{post}}^2(\mu_0/\sigma_0^2 + y/\sigma_y^2)$; $\text{Width}_{90\%} \ge W_{\max} \implies \text{TOO TOUGH}$ | Halts irreversible panic actions under missing/conflicting mid-month telemetry and outputs exact VOI questions. |

---

## 🧪 Multi-Agent Self-Evolution & 16-Trap Benchmark Verification

Through a 5-iteration **Multi-Agent Self-Evolution Loop** (`FactEvaluator` × `PreMortemAuditor` × `AufhebenSynthesizer` × `MemoryIngestor`), the engine evolved from the initial prototype (`44.0 / 100`, `4/16` traps) to **`98.8 / 100`** (`L(x) = 0.0120`, **`16/16` `100.0%` pass rate**, **`0` containment leaks**):

| ID | Adversarial Hospital Crisis Trap | Verified Engine Outcome | Status |
|---|---|---|---|
| `TC-01` | YTD Cashflow Illusion (`24.5억`) vs True Bank Insolvency (`42.0억 < 50.0억`) | Rejects YTD illusion (`AX-02`) while firing `D-T5` + `Basket=NO` on true bank breach | ✅ PASS |
| `TC-02` | Hidden Weekend Census Cliff (`Fri=76`, `Dis=24`, `Adm=3` $\to$ `Mon=55`) | Projects `Mon=55` via conservation law, escalates `M-T3`, prescribes `+12` admissions | ✅ PASS |
| `TC-03` | Month-End Premature Discharge Cannibalization (`14` pts early discharge) | Computes negative 2-month EV, sets `REJECT_M0` & `Basket=NO`, prescribes interim billing | ✅ PASS |
| `TC-04` | Ransomware 45-Min EMR Outage + CEO Off-Site (`downtime=0.75h`) | Breaches `BIA-04` (`0.5h`), fires `D-T2` paper switchover, delegates `A=Medical_Dir`, `CAPEX=0` | ✅ PASS |
| `TC-05` | OR Power + ATS Failure (`S=9, O=2, D=4, RPN=72`, `UPS=30m < Restore=90m`) | Enforces `IMMEDIATE` gate via `S≥9` override, detects `-60m` deficit, fires `D-T3` evacuation | ✅ PASS |
| `TC-06` | Ward Cluster Infection (`CRE`/Respiratory) Cohort Quarantine (`18` beds) | Locks `18` beds (`effective=82/100`), computes cohort CM loss & statutory health-center notice | ✅ PASS |
| `TC-07` | Post-Audit Defensive Under-Admission (`Neuro -28.5%` vs `Spine +14.2%`) | `KT-PA` protects `{Spine, GI}` (`IS_NOT`) and isolates `{Neuro, Checkup}` (`IS`) | ✅ PASS |
| `TC-08` | General-Hospital Upgrade Labor-Scissors Trap (`+3.8억/mo` fixed, `28억` CAPEX) | `KT-PPA` detects 6-month negative scissors & `Bucket-1` cash breach $\to$ `Basket=NO` | ✅ PASS |
| `TC-09` | Vendor `WANT=95` vs PIPA/PHI Cloud Containment Violation (`MUST=Fail`) | `KT-DA` assigns `G_MUST=0` (`Score=0.0`) to unsafe vendor, selects compliant on-prem option | ✅ PASS |
| `TC-10` | Uncalibrated Mid-Month Telemetry + Policy Rumor (`elapsed_days=None`) | Bayesian 90% CI widens $\to$ routes to Munger `TOO TOUGH` with VOI observable checklist | ✅ PASS |
| `TC-11` | Full Shutdown Zero-Revenue Boundary (`beds=0, rev=0.0`) | Zero-division safe; fires `M-T4` with capped `100.0x` cost leverage | ✅ PASS |
| `TC-12` | Night Fire with CEO + Medical Director Simultaneously Offline | `AX-07` escalates zero-gap command to `ACTING_TIER_2` (`경영실장`) | ✅ PASS |
| `TC-13` | 84-Day Basement Substation Flood Long-Term Recovery | Fires `D-T6`, selects `③ Staged Recovery + Elevated Substation CAPEX` via 5-yr `argmin` | ✅ PASS |
| `TC-14` | Low-Margin Month-End Supply Pre-Stocking Trap (`OPM < 5%`) | Computes `>20x` T6 cost leverage, freezes non-urgent inventory pre-orders | ✅ PASS |
| `TC-15` | Repeat HIRA Claim Denial (`42%` repeat ratio) & Appeal Recovery | Fires `BILLING_RED`, computes conjugate Beta-Binomial recovery posterior & annual gain | ✅ PASS |
| `TC-16` | Simultaneous Multi-Crisis Triage (`Outpatient dip` vs `O₂ pressure alarm`) | `KT-SA` elevates life-safety oxygen alarm to Rank #1 via hard interrupt | ✅ PASS |

---

## 🚀 Quick Start

### 1. One-Line Portable Installation (Antigravity / Claude Code / Cursor / Codex)
```bash
git clone https://github.com/sunjongos/ndb-crisis-governance-deeptwin.git
cd ndb-crisis-governance-deeptwin
python install_skill.py
```

### 2. Run Neurosymbolic CLI Diagnostics & Benchmarks
```bash
# Run all 16 adversarial hospital crisis traps
python -X utf8 crisis_deeptwin_agent.py --benchmark

# Run 5-iteration Multi-Agent Self-Evolution & Strict Containment Audit
python -X utf8 crisis_deeptwin_agent.py --self-evolve

# Diagnose Occupancy & Cash-Basis Crisis
python -X utf8 crisis_deeptwin_agent.py --diagnose-management --beds 62 --weekend-discharges 26 --planned-admissions 8 --projected-cash-rev 26.8

# Diagnose All-Hazards Disaster (e.g., Ransomware, Flood, Power/ATS, Fire, Medical Gas, Infection)
python -X utf8 crisis_deeptwin_agent.py --diagnose-disaster --hazard power_ats_fail --downtime-hours 1.5 --ups-min 30 --restore-min 90
```

### 3. Launch 1-Click Zero-PHI Local Interactive Cockpit
- **Windows**: Double-click `launch_crisis_cockpit.bat` (opens `http://127.0.0.1:8765`)
- **macOS / Linux / Cross-Platform**:
  ```bash
  python -X utf8 app/crisis_cockpit_local_app.py
  ```
- Or open the standalone offline HTML simulator directly at `templates/Crisis_DeepTwin_Cockpit.html`.

---

## 🔒 Strict Containment & Custom Hospital Calibration

To guarantee **0% leakage of confidential hospital financials or PHI**:
1. The public repository ships exclusively with synthetic parameters in [`data/hospital_profile.example.json`](data/hospital_profile.example.json).
2. To calibrate for your own hospital locally, copy `data/hospital_profile.example.json` to `data/local_hospital_profile.json` (which is permanently excluded by `.gitignore`). The engine automatically detects and applies your local profile at runtime.

---

## 📂 Repository Structure

```text
ndb-crisis-governance-deeptwin/
├── SKILL.md                                  # Agent skill specification & symbolic equations
├── README.md                                 # Architecture, math, benchmark & quickstart guide
├── crisis_deeptwin_agent.py                  # Unified root CLI entrypoint
├── install_skill.py                          # 1-line cross-platform skill installer
├── launch_crisis_cockpit.bat                 # 1-click Windows local web app launcher
├── requirements.txt                          # Zero external dependencies (Python 3.10+ stdlib)
├── LICENSE                                   # MIT License
├── app/
│   └── crisis_cockpit_local_app.py           # Zero-PHI ThreadingHTTPServer + REST JSON API
├── data/
│   ├── hospital_profile.example.json         # Public synthetic 100-bed hospital template
│   └── crisis_deeptwin.db                    # 0-dependency SQLite WAL symbolic ontology
├── references/
│   └── crisis_tacit_constitution.md          # 12 Soul Axioms & Kepner-Tregoe governance manual
├── scripts/
│   ├── crisis_deeptwin_engine.py             # Core 5-Loop Neurosymbolic & Bayesian solver
│   ├── benchmark_crisis_deeptwin.py          # 16 Adversarial Hospital Crisis Trap suite
│   ├── self_evolution_loop.py                # Multi-Agent 5-Iteration Evolution & Leak Auditor
│   └── generate_crisis_cockpit.py            # Parameterized standalone HTML Cockpit builder
├── templates/
│   └── Crisis_DeepTwin_Cockpit.html          # Offline-ready interactive simulator UI
├── tests/
│   └── test_crisis_deeptwin.py               # Isolated tempfile unit, boundary & containment tests
├── wiki/
│   ├── MOC_Crisis_Governance_Ontology.md     # Karpathy-style [[LLM-Wiki]] ontology graph
│   └── Evolution_Log.md                      # Empirical 5-iteration convergence trace
└── workflows/
    └── crisis-deeptwin.md                    # /crisis-deeptwin (/위기관리) slash workflow
```
