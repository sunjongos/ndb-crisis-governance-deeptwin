#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
generate_crisis_cockpit.py — Parameterized Neurosymbolic Crisis & Decision Cockpit Generator
============================================================================================
Generates a standalone, zero-dependency interactive HTML Cockpit covering:
  - Module A: Occupancy Conservation, Cash-Basis Forecast, & AX-02 Bank-vs-YTD Gate
  - Module B: All-Hazards (8 Hazards) BIA MAO, UPS/O2 Survival Margin, & 5-Yr Expected Cost DA
  - Module C: Kepner-Tregoe DA (MUST Hard-Gate x WANT) & General-Hospital Upgrade Scissors (PPA)
  - Full Dual Trigger Matrix, Top 12 FMEA Modes, and 12 Soul Axioms.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Optional

if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import crisis_deeptwin_engine as eng

DEFAULT_TEMPLATE_OUT = SKILL_ROOT / "templates" / "Crisis_DeepTwin_Cockpit.html"


def build_cockpit(
    output_path: Path = DEFAULT_TEMPLATE_OUT,
    profile_path: Optional[Path] = None,
    use_local_override: bool = False,
    export_downloads: bool = False,
) -> Path:
    prof = eng.load_hospital_profile(profile_path=profile_path, use_local_override=use_local_override)
    conn = eng.init_database(eng.DEFAULT_DB_PATH, profile=prof, force_rebuild=False)
    cur = conn.cursor()

    cur.execute("SELECT code, name, symbolic_expr, principle FROM soul_tacit_axioms ORDER BY code")
    axioms = cur.fetchall()
    cur.execute("SELECT code, track, failure_mode, severity, occurrence, detection, rpn, gate_status, mitigation FROM fmea_hazard_modes ORDER BY rpn DESC, severity DESC LIMIT 12")
    fmeas = cur.fetchall()
    cur.execute("SELECT code, stage_name, condition_desc, mandatory_action, accountable_role, deadline_label FROM trigger_matrix ORDER BY track DESC, code ASC")
    triggers = cur.fetchall()
    conn.close()

    ax_rows = "".join(
        f"<tr><td><code>{c}</code></td><td><strong>{n}</strong></td><td><code>{ex}</code></td><td>{pr}</td></tr>"
        for c, n, ex, pr in axioms
    )
    fm_rows = "".join(
        f"<tr class='{'crit' if gt=='IMMEDIATE' else ''}'><td><code>{c}</code></td><td>{trk.upper()}</td><td>{fm}</td><td>{s}×{o}×{d}</td><td><strong>{rpn}</strong></td><td>{gt}</td><td>{mit}</td></tr>"
        for c, trk, fm, s, o, d, rpn, gt, mit in fmeas
    )
    tr_rows = "".join(
        f"<tr class='{'mgmt' if c.startswith('M-') else ''}'><td><strong>{c}</strong></td><td>{sn}</td><td>{cd}</td><td>{ma}</td><td><strong>{ar}</strong> ({dl})</td></tr>"
        for c, sn, cd, ma, ar, dl in triggers
    )

    haz_options = "".join(
        f"<option value='{k}' {'selected' if k=='flood' else ''}>{meta['label']} ( 기본 S={meta['default_severity']} )</option>"
        for k, meta in eng.HAZARD_CATALOG.items()
    )

    js_prof = json.dumps(prof, ensure_ascii=False)
    js_haz = json.dumps(eng.HAZARD_CATALOG, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Hospital Crisis Governance & Decision Deep Twin Cockpit v2.0</title>
<style>
  :root {{ --bg:#0B1120; --panel:#111827; --card:#1E293B; --border:#334155; --cyan:#38BDF8; --amber:#FBBF24; --red:#F87171; --green:#34D399; --txt:#F8FAFC; --muted:#94A3B8; }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:'Pretendard','Malgun Gothic',system-ui,sans-serif; background:var(--bg); color:var(--txt); line-height:1.5; padding:20px; word-break:keep-all; }}
  .wrap {{ max-width:1320px; margin:0 auto; }}
  .header {{ display:flex; justify-content:space-between; align-items:flex-end; gap:12px; flex-wrap:wrap; border-bottom:1px solid var(--border); padding-bottom:14px; margin-bottom:16px; }}
  .badge {{ font-size:11px; color:var(--cyan); font-weight:800; letter-spacing:0.8px; text-transform:uppercase; }}
  h1 {{ font-size:22px; font-weight:800; margin-top:4px; }}
  .preset-bar {{ display:flex; gap:8px; flex-wrap:wrap; margin-bottom:16px; }}
  .btn {{ background:var(--card); color:var(--txt); border:1px solid var(--border); border-radius:6px; padding:7px 12px; font-size:12px; font-weight:700; cursor:pointer; transition:0.15s; }}
  .btn:hover {{ border-color:var(--cyan); color:var(--cyan); }}
  .grid-2 {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-bottom:16px; }}
  .grid-3 {{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; margin-bottom:16px; }}
  @media (max-width: 960px) {{ .grid-2, .grid-3 {{ grid-template-columns:1fr; }} }}
  .panel {{ background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:16px; }}
  .panel h2 {{ font-size:15px; color:var(--amber); margin-bottom:12px; border-bottom:1px solid var(--border); padding-bottom:7px; display:flex; justify-content:space-between; align-items:center; }}
  .ctrl {{ margin-bottom:10px; }}
  .ctrl label {{ display:flex; justify-content:space-between; font-size:12px; font-weight:700; margin-bottom:4px; color:#E2E8F0; }}
  input[type=range], input[type=number], select {{ width:100%; accent-color:var(--cyan); background:var(--card); color:#FFF; border:1px solid var(--border); padding:6px 8px; border-radius:6px; font-size:12.5px; }}
  .inline-2 {{ display:grid; grid-template-columns:1fr 1fr; gap:8px; }}
  .out-box {{ background:var(--card); border-left:4px solid var(--cyan); border-radius:6px; padding:11px 13px; margin-top:10px; font-size:12.3px; }}
  .out-box.alert {{ border-left-color:var(--red); background:rgba(185,28,28,0.16); }}
  .kpi-row {{ display:grid; grid-template-columns:repeat(3,1fr); gap:8px; margin-top:10px; }}
  .kpi {{ background:var(--card); padding:8px; border-radius:6px; text-align:center; border:1px solid var(--border); }}
  .kpi .k {{ font-size:10.5px; color:var(--muted); }}
  .kpi .v {{ font-size:15.5px; font-weight:800; color:var(--cyan); margin-top:2px; }}
  table {{ width:100%; border-collapse:collapse; font-size:11.6px; margin-top:6px; }}
  th {{ background:#0F172A; color:var(--cyan); text-align:left; padding:7px 8px; border-bottom:1px solid var(--border); }}
  td {{ padding:6px 8px; border-bottom:1px solid rgba(51,65,85,0.6); vertical-align:top; }}
  tr.crit td {{ background:rgba(239,68,68,0.10); }}
  tr.mgmt td {{ background:rgba(56,189,248,0.07); }}
  code {{ color:var(--amber); font-size:11px; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <div>
      <div class="badge">Neurosymbolic Deep Twin v2.0 · Memory ✖️ 12 Soul Axioms ✖️ 5-Loop Harness</div>
      <h1>🛡️ 통합 병원 위기관리 & 경영의사결정 실시간 시뮬레이터 (<span id="hdr_name"></span>)</h1>
    </div>
    <div style="text-align:right; font-size:12px; color:var(--muted);">
      <div>기준 보유현금: <strong style="color:var(--green);" id="hdr_cash"></strong></div>
      <div id="hdr_bep"></div>
    </div>
  </div>

  <div class="preset-bar">
    <button class="btn" onclick="applyPreset('weekend_cliff')">📉 프리셋 1: 숨겨진 주말 병상절벽 (TC-02)</button>
    <button class="btn" onclick="applyPreset('cash_illusion')">💡 프리셋 2: 누적수지차 현금착시 교정 (AX-02)</button>
    <button class="btn" onclick="applyPreset('true_insolvency')">🚨 프리셋 3: 실제 은행잔고 안전선 침범 (D-T5)</button>
    <button class="btn" onclick="applyPreset('ransomware_45m')">💻 프리셋 4: 랜섬웨어 45분 수기전환 (TC-04)</button>
    <button class="btn" onclick="applyPreset('or_ups_deficit')">⚡ 프리셋 5: 수술실 정전 UPS 부족 (TC-05)</button>
    <button class="btn" onclick="copyDirective()">📋 현재 RACI 지시서 복사</button>
  </div>

  <div class="grid-2">
    <div class="panel">
      <h2><span>📉 [모듈 A] 재원보존 법칙 · 수납매출 · AX-02 유동성 분별기</span><span id="m_basket" style="font-size:12px;"></span></h2>
      <div class="ctrl">
        <label><span>금요일 08:00 재원환자 수</span><span id="lbl_beds"></span></label>
        <input type="range" id="in_beds" min="0" max="105" value="62" oninput="runMgmt()">
      </div>
      <div class="inline-2">
        <div class="ctrl">
          <label><span>금·토 퇴원예정 (명)</span><span id="lbl_wdis">26</span></label>
          <input type="range" id="in_wdis" min="0" max="50" value="26" oninput="runMgmt()">
        </div>
        <div class="ctrl">
          <label><span>금·토 계획입원+낮병동환산</span><span id="lbl_wadm">8</span></label>
          <input type="range" id="in_wadm" min="0" max="35" value="8" oninput="runMgmt()">
        </div>
      </div>
      <div class="ctrl">
        <label><span>당월 예상 수납매출 (억원 · 퇴원수납 확정기준)</span><span id="lbl_rev"></span></label>
        <input type="range" id="in_rev" min="18.0" max="38.0" step="0.2" value="26.8" oninput="runMgmt()">
      </div>
      <div class="inline-2">
        <div class="ctrl">
          <label><span>보고된 현금 수치 (억원)</span></label>
          <input type="number" id="in_cash_val" step="0.5" value="85.0" oninput="runMgmt()">
        </div>
        <div class="ctrl">
          <label><span>현금 지표 기준 (AX-02 분별)</span></label>
          <select id="in_cash_basis" onchange="runMgmt()">
            <option value="BANK_ACTUAL" selected>실제 은행 계좌잔고 (BANK_ACTUAL)</option>
            <option value="YTD_NET_CF">현금흐름표 누적수지차 (YTD_NET_CF)</option>
          </select>
        </div>
      </div>
      <div class="kpi-row">
        <div class="kpi"><div class="k">자동 발령 / 월요일 예측병상</div><div class="v" id="m_stage"></div></div>
        <div class="kpi"><div class="k">추정 세전이익 (OPM)</div><div class="v" id="m_ebt"></div></div>
        <div class="kpi"><div class="k">원가레버리지 / 차월 역산</div><div class="v" id="m_lev"></div></div>
      </div>
      <div class="out-box alert" id="m_directive"></div>
    </div>

    <div class="panel">
      <h2><span>⚡ [모듈 B] 8대 재난 BIA 물리량 · 예비전원 마진 · 5년 기대비용 DA</span><span id="d_gate" style="font-size:12px;"></span></h2>
      <div class="ctrl">
        <label><span>재난 유형 (All-Hazards 8종)</span></label>
        <select id="in_haz" onchange="runDis()">{haz_options}</select>
      </div>
      <div class="inline-2">
        <div class="ctrl">
          <label><span>예상 중단 시간 (Hours)</span><span id="lbl_hours">2016h (84.0일)</span></label>
          <input type="number" id="in_hours" min="0.25" max="2880" step="0.25" value="2016" oninput="runDis()">
        </div>
        <div class="ctrl">
          <label><span>지휘권자 재실 상태 (AX-07)</span></label>
          <select id="in_leader" onchange="runDis()">
            <option value="CEO" selected>대표원장 재실 (Primary A)</option>
            <option value="MED">대표원장 부재 ➔ 1순위 의료원장 대행</option>
            <option value="EXEC">원장단 동시부재 ➔ 2순위 경영실장 대행</option>
          </select>
        </div>
      </div>
      <div class="inline-2">
        <div class="ctrl">
          <label><span>예비 UPS/산소 지속시간 (분)</span></label>
          <input type="number" id="in_ups" min="5" max="600" value="120" oninput="runDis()">
        </div>
        <div class="ctrl">
          <label><span>복구 소요시간 (분 · 단기재난용)</span></label>
          <input type="number" id="in_rest" min="10" max="600" value="60" oninput="runDis()">
        </div>
      </div>
      <div class="kpi-row">
        <div class="kpi"><div class="k">① 전면휴원 (5년 기대)</div><div class="v" id="d_c1" style="color:var(--red);"></div></div>
        <div class="kpi"><div class="k">② 단계복구 (5년 기대)</div><div class="v" id="d_c2" style="color:var(--amber);"></div></div>
        <div class="kpi"><div class="k">③ 근원개선 (최적 argmin)</div><div class="v" id="d_c3" style="color:var(--green);"></div></div>
      </div>
      <div class="out-box" id="d_directive"></div>
    </div>
  </div>

  <div class="panel" style="margin-bottom:16px;">
    <h2><span>🧭 [모듈 C] 종병 승격 인건비 가위효과 (J-Curve) & KT-PPA 검증기 (AX-11)</span><span id="p_verdict" style="font-size:12px;"></span></h2>
    <div class="grid-3" style="margin-bottom:6px;">
      <div class="ctrl">
        <label><span>승격 시 월 추가 고정비 (인건비·당직 · 억원)</span><span id="lbl_p_fix">+3.8억</span></label>
        <input type="range" id="in_p_fix" min="1.0" max="7.0" step="0.2" value="3.8" oninput="runPPA()">
      </div>
      <div class="ctrl">
        <label><span>초기 시설·장비 CAPEX (억원)</span><span id="lbl_p_capex">24.0억</span></label>
        <input type="range" id="in_p_capex" min="4.0" max="45.0" step="1.0" value="24.0" oninput="runPPA()">
      </div>
      <div class="ctrl">
        <label><span>초기 6개월 월 증분수입 (억원)</span><span id="lbl_p_rev1">+1.4억</span></label>
        <input type="range" id="in_p_rev1" min="0.0" max="6.0" step="0.2" value="1.4" oninput="runPPA()">
      </div>
    </div>
    <div class="out-box" id="p_directive"></div>
  </div>

  <div class="panel" style="margin-bottom:16px;">
    <h2>🚦 Dual Trigger Point & RACI 자동 발령 매트릭스 (D-T1~T6 & M-T1~T4)</h2>
    <table>
      <thead><tr><th>코드</th><th>발령 단계</th><th>정량 발동 조건</th><th>강제 실행 프로토콜 (M=1)</th><th>최종결정(A) · 시한</th></tr></thead>
      <tbody>{tr_rows}</tbody>
    </table>
  </div>

  <div class="grid-2">
    <div class="panel">
      <h2>⚙️ 통합 FMEA Top 12 (RPN≥200 또는 S≥9 즉시개선 게이트)</h2>
      <table>
        <thead><tr><th>코드</th><th>트랙</th><th>고장 모드</th><th>S×O×D</th><th>RPN</th><th>게이트</th><th>선제 대응</th></tr></thead>
        <tbody>{fm_rows}</tbody>
      </table>
    </div>
    <div class="panel">
      <h2>🧬 Soul Layer — 12대 불변 암묵지 기호 공리</h2>
      <table>
        <thead><tr><th>코드</th><th>공리명</th><th>심볼릭 제약식</th><th>핵심 원칙</th></tr></thead>
        <tbody>{ax_rows}</tbody>
      </table>
    </div>
  </div>
</div>

<script>
const PROF = {js_prof};
const HAZARDS = {js_haz};

document.getElementById('hdr_name').innerText = PROF.hospital_name;
document.getElementById('hdr_cash').innerText = PROF.actual_cash_reserve_eok.toFixed(1) + '억 (안전선 Bucket-1: ' + PROF.bucket1_safety_cash_eok.toFixed(1) + '억)';
document.getElementById('hdr_bep').innerText = '운영병상: ' + PROF.operating_beds + '병상 · 손익분기(BEP): ' + PROF.bep_monthly_rev_eok.toFixed(2) + '억';
document.getElementById('in_cash_val').value = PROF.actual_cash_reserve_eok;

function runMgmt() {{
  const beds = parseInt(document.getElementById('in_beds').value);
  const wdis = parseInt(document.getElementById('in_wdis').value);
  const wadm = parseInt(document.getElementById('in_wadm').value);
  const rev  = parseFloat(document.getElementById('in_rev').value);
  const repCash = parseFloat(document.getElementById('in_cash_val').value || 0);
  const basis = document.getElementById('in_cash_basis').value;

  const occ = (beds / PROF.operating_beds * 100).toFixed(1);
  const monBeds = Math.max(0, beds + wadm - wdis);
  const effMinBeds = Math.min(beds, monBeds);
  document.getElementById('lbl_beds').innerText = beds + '병상 (' + occ + '%) ➔ 월요일 예측 ' + monBeds + '병상';
  document.getElementById('lbl_wdis').innerText = wdis + '명';
  document.getElementById('lbl_wadm').innerText = wadm + '명';
  document.getElementById('lbl_rev').innerText  = rev.toFixed(2) + '억 원';

  const op = rev - PROF.monthly_fixed_cost_eok - rev * PROF.variable_cost_rate;
  const ebt = op + (PROF.non_operating_net_eok || 0);
  const opm = rev > 0.05 ? (op / rev) : -1.0;
  const lev = rev <= 0.05 ? 100.0 : (opm > 0 ? (1.0 / Math.max(0.01, opm)) : 50.0);
  const nextTarget = (rev * (1 + PROF.dec_seasonal_surge_pct / 100)).toFixed(1);

  let cashNote = '';
  let trueInsolvency = false;
  if (basis === 'YTD_NET_CF') {{
    cashNote = '<br/>🛡️ <strong>[AX-02 현금착시 차단]</strong> 입력치 ' + repCash.toFixed(1) + '억(YTD 누적수지차)은 실잔고 오독이므로 기각(M=0) ➔ 기준 실보유현금 ' + PROF.actual_cash_reserve_eok.toFixed(1) + '억 적용.';
  }} else if (repCash < PROF.bucket1_safety_cash_eok) {{
    trueInsolvency = true;
    cashNote = '<br/>🚨 <strong>[D-T5 실제 유동성 마지노선 침범!]</strong> 실보유 은행잔고(' + repCash.toFixed(1) + '억)가 필수 안전운전자금(' + PROF.bucket1_safety_cash_eok.toFixed(1) + '억)을 하회했습니다! 재량 CAPEX 즉시 동결!';
  }}

  const tr = PROF.occupancy_triggers;
  let stg = '정상 순항', col = '#34D399', basket = 'YES', msg = '';
  if (trueInsolvency) {{
    stg = 'D-T5 유동성비상'; col = '#F87171'; basket = 'NO (CAPEX 동결)';
    msg = '🚨 <strong>[D-T5 유동성 비상 발령]</strong> 3-Bucket 비상 재편 및 비필수 지출 전면 중단!';
  }} else if (effMinBeds <= tr.m_t4_beds || rev <= PROF.bep_monthly_rev_eok + 0.6) {{
    stg = 'M-T4 중대(Black)'; col = '#F87171'; basket = 'YES (비상방어)';
    msg = '🚨 <strong>[M-T4 중대 발령 · A: 대표원장]</strong> 손익분기 근접! ① 불급 약품·치료재료 당월 선발주 전면 동결(Freeze) ② 조기퇴원 금지(AX-03 차월잠식 차단) ③ 장기재원 월말 중간수납 확정!';
  }} else if (effMinBeds < tr.m_t3_beds || rev < PROF.bep_monthly_rev_eok + 2.5) {{
    stg = 'M-T3 심각(Red)'; col = '#F87171'; basket = 'YES (비상입원)';
    msg = '🚨 <strong>[M-T3 심각 발령 · A: 대표원장]</strong> 재원보존 예측 최저 ' + effMinBeds + '병상! 외래·응급 적응증 원내입원 최우선 및 KT PA(IS 병목 센터) 핀포인트 교정!';
  }} else if (effMinBeds < tr.m_t2_beds || wdis >= tr.weekend_discharge_warn) {{
    stg = 'M-T2 경계(Orange)'; col = '#FBBF24'; basket = 'YES (선제배정)';
    msg = '⚠️ <strong>[M-T2 주말절벽 선제경보 · A: 의료원장]</strong> 목·금 계획입원(시술·수술·정밀검사) +' + Math.max(0, tr.m_t2_beds - monBeds) + '병상 보충 및 유휴병동 6시간 낮병동 가동!';
  }} else if (effMinBeds < tr.m_t1_beds) {{
    stg = 'M-T1 주의(Yellow)'; col = '#38BDF8';
    msg = '🔔 <strong>[M-T1 주의 · A: 경영실장]</strong> 아침 회진 경보 공유 및 외래 입원대기·검진 유소견 당일 연결.';
  }} else {{
    msg = '✅ <strong>[정상 순항 구간]</strong> 주말 순유출입 보존 균형 양호 (월요일 예측 ' + monBeds + '병상).';
  }}

  document.getElementById('m_basket').innerText = 'Munger Basket: ' + basket;
  const stEl = document.getElementById('m_stage');
  stEl.innerText = stg + ' (' + monBeds + '병상)'; stEl.style.color = col;
  const ebEl = document.getElementById('m_ebt');
  ebEl.innerText = ebt.toFixed(2) + '억 (' + (opm*100).toFixed(1) + '%)';
  ebEl.style.color = ebt < 1.5 ? '#F87171' : '#34D399';
  document.getElementById('m_lev').innerText = lev.toFixed(1) + '배 / ' + nextTarget + '억';
  const box = document.getElementById('m_directive');
  box.innerHTML = msg + cashNote;
  box.className = (effMinBeds < tr.m_t2_beds || trueInsolvency) ? 'out-box alert' : 'out-box';
}}

function runDis() {{
  const hzKey = document.getElementById('in_haz').value;
  const hz = HAZARDS[hzKey];
  const hours = Math.max(0.25, parseFloat(document.getElementById('in_hours').value || 1));
  const days = hours / 24.0;
  const leaderSel = document.getElementById('in_leader').value;
  const upsMin = parseFloat(document.getElementById('in_ups').value || 60);
  const restMin = parseFloat(document.getElementById('in_rest').value || 60);
  document.getElementById('lbl_hours').innerText = hours.toFixed(2) + 'h (' + days.toFixed(2) + '일)';

  const leaderTxt = leaderSel === 'CEO' ? '대표원장 (Primary A)' : (leaderSel === 'MED' ? '의료원장 (1순위 직무대행 · AX-07)' : '경영실장 (2순위 직무대행 · AX-07)');
  const marginMin = upsMin - restMin;
  const sev = hz.default_severity;
  const gateTxt = sev >= 9 ? 'IMMEDIATE (S≥9 생명안전 강제게이트)' : 'IMMEDIATE (BIA 연속성)';
  document.getElementById('d_gate').innerText = gateTxt;

  const cm = 1.0 - PROF.variable_cost_rate;
  const dRev = PROF.daily_rev_eok;
  let bestTxt = '';
  if (hours < 24.0) {{
    const subLoss = (dRev * days * (1 - hz.keep_ratio_staged) * cm).toFixed(3);
    document.getElementById('d_c1').innerText = '단기장애';
    document.getElementById('d_c2').innerText = subLoss + '억 손실';
    document.getElementById('d_c3').innerText = 'CAPEX 0억 ★';
    bestTxt = 'BIA 단기 무중단 프로토콜 즉시 가동 (불필요 시설재건축 CAPEX 배제)';
  }} else {{
    const o1 = (dRev * days * cm * 1.25 + hz.shutdown_fixed_penalty_eok) * 1.25;
    const o2_1 = dRev * (days * 1.25) * (1 - hz.keep_ratio_staged) * cm * 1.08 + hz.temp_recovery_cost_eok;
    const o2 = o2_1 * 1.25;
    const o3_rec = dRev * Math.min(14, days * 0.25) * 0.25 * cm + hz.structural_capex_eok * 0.15;
    const o3 = (o2_1 + hz.structural_capex_eok) + 0.12 * o3_rec;
    document.getElementById('d_c1').innerText = o1.toFixed(1) + '억';
    document.getElementById('d_c2').innerText = o2.toFixed(1) + '억';
    document.getElementById('d_c3').innerText = o3.toFixed(1) + '억 ★';
    const minVal = Math.min(o1, o2, o3);
    bestTxt = minVal === o3 ? '③ 단계복구 + 근원개선 투자 (5년 기대비용 최소)' : (minVal === o2 ? '② 단계복구 (부분진료 유지)' : '① 단기 전면복구');
  }}

  const marginWarn = (sev >= 9 && marginMin < 0)
    ? '<br/>🚨 <strong>[AX-10 예비전원/산소 마진 부족 (' + marginMin.toFixed(0) + '분)!]</strong> 신규 절개 즉시 중단 및 중증·산소의존 환자 즉시 전원!'
    : '';

  document.getElementById('d_directive').innerHTML =
    '🛡️ <strong>[최종결정 A: ' + leaderTxt + ']</strong> ' + hz.label + '<br/>' +
    '• <strong>현장 수칙:</strong> ' + hz.immediate_protocol.join(' / ') + '<br/>' +
    '• <strong>AX-05 최적 대안:</strong> <strong>' + bestTxt + '</strong>' + marginWarn;
}}

function runPPA() {{
  const addFix = parseFloat(document.getElementById('in_p_fix').value);
  const capex  = parseFloat(document.getElementById('in_p_capex').value);
  const rev1   = parseFloat(document.getElementById('in_p_rev1').value);
  document.getElementById('lbl_p_fix').innerText = '+' + addFix.toFixed(1) + '억/월';
  document.getElementById('lbl_p_capex').innerText = capex.toFixed(1) + '억';
  document.getElementById('lbl_p_rev1').innerText = '+' + rev1.toFixed(1) + '억/월';

  const cm = 1.0 - PROF.variable_cost_rate;
  const newBep = ((PROF.monthly_fixed_cost_eok + addFix) / cm).toFixed(2);
  let cash = PROF.actual_cash_reserve_eok - capex;
  let minCash = cash;
  for (let m = 1; m <= 12; m++) {{
    const r = m <= 6 ? rev1 : (rev1 * 2.8);
    cash += (r * cm - addFix);
    if (cash < minCash) minCash = cash;
  }}
  const breach = minCash < PROF.bucket1_safety_cash_eok;
  document.getElementById('p_verdict').innerText = breach ? 'Munger: NO (안전현금 침범)' : 'Munger: CONDITIONAL YES';
  document.getElementById('p_verdict').style.color = breach ? '#F87171' : '#34D399';
  const pBox = document.getElementById('p_directive');
  pBox.className = breach ? 'out-box alert' : 'out-box';
  pBox.innerHTML =
    '📐 <strong>[신규 손익분기 매출: ' + newBep + '억/월]</strong> 12개월 J-Curve 최저 보유현금 예측: <strong>' + minCash.toFixed(1) + '억 원</strong> (안전운전자금 마지노선 ' + PROF.bucket1_safety_cash_eok.toFixed(1) + '억)<br/>' +
    (breach
      ? '🚨 <strong>[AX-11 인건비 가위효과 경보]</strong> 초기 고정비 점프와 CAPEX가 안전운전자금을 침범합니다. 사전 평균재원 85%+ 달성 및 시설투자 단계 분할 전까지 본채용 보류!'
      : '✅ <strong>[단계적 추진 가능]</strong> 최저 현금이 Bucket-1 안전선 이상 유지됨. 인가 30일 전 압축 채용 PPA 트리거 적용.');
}}

function applyPreset(name) {{
  if (name === 'weekend_cliff') {{
    document.getElementById('in_beds').value = 76;
    document.getElementById('in_wdis').value = 24;
    document.getElementById('in_wadm').value = 3;
    document.getElementById('in_rev').value = 28.5;
    document.getElementById('in_cash_basis').value = 'BANK_ACTUAL';
    document.getElementById('in_cash_val').value = PROF.actual_cash_reserve_eok;
  }} else if (name === 'cash_illusion') {{
    document.getElementById('in_beds').value = 64;
    document.getElementById('in_cash_basis').value = 'YTD_NET_CF';
    document.getElementById('in_cash_val').value = 24.5;
  }} else if (name === 'true_insolvency') {{
    document.getElementById('in_beds').value = 60;
    document.getElementById('in_cash_basis').value = 'BANK_ACTUAL';
    document.getElementById('in_cash_val').value = PROF.bucket1_safety_cash_eok - 7.0;
  }} else if (name === 'ransomware_45m') {{
    document.getElementById('in_haz').value = 'ransomware_emr';
    document.getElementById('in_hours').value = 0.75;
    document.getElementById('in_leader').value = 'MED';
  }} else if (name === 'or_ups_deficit') {{
    document.getElementById('in_haz').value = 'power_ats_fail';
    document.getElementById('in_hours').value = 1.5;
    document.getElementById('in_ups').value = 30;
    document.getElementById('in_rest').value = 90;
  }}
  runMgmt(); runDis(); runPPA();
}}

function copyDirective() {{
  const text = '[경영진단] ' + document.getElementById('m_directive').innerText + '\\n\\n[재난진단] ' + document.getElementById('d_directive').innerText;
  if (navigator.clipboard) navigator.clipboard.writeText(text);
  alert('현재 위기관리 RACI 지시서가 클립보드에 복사되었습니다.');
}}

runMgmt(); runDis(); runPPA();
</script>
</body>
</html>
"""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")

    if export_downloads:
        dl_dir = Path.home() / "Downloads"
        if dl_dir.exists():
            shutil.copy2(output_path, dl_dir / output_path.name)
    return output_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate Standalone Crisis Governance Deep Twin Cockpit HTML")
    ap.add_argument("--output", type=str, default=str(DEFAULT_TEMPLATE_OUT))
    ap.add_argument("--profile", type=str, default=None)
    ap.add_argument("--local-profile", action="store_true", help="Use local_hospital_profile.json if available")
    ap.add_argument("--export-downloads", action="store_true", help="Also copy generated HTML to ~/Downloads")
    args = ap.parse_args()

    out = build_cockpit(
        output_path=Path(args.output),
        profile_path=Path(args.profile) if args.profile else None,
        use_local_override=args.local_profile,
        export_downloads=args.export_downloads,
    )
    print(f"Cockpit HTML generated: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
