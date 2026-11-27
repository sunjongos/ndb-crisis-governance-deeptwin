# 🕸️ MOC — Hospital Crisis Governance & Decision Ontology (`[[LLM-Wiki]]`)

본 지식그래프 인덱스(Map of Content)는 **병원 위기관리·경영의사결정 Neurosymbolic Deep Twin v2.0**의 기호 공리(`Soul Layer`), 재난 업무영향분석(`BIA`), 고장모드영향분석(`FMEA`), Kepner-Tregoe 4대 솔버, 그리고 자가진화 기록(`Evolution_Log`)을 양방향 위키링크로 연결합니다.

---

## 1. Core Ontology Pillars
- `[[Soul_Layer_12_Axioms]]` ➔ [crisis_tacit_constitution.md](../references/crisis_tacit_constitution.md)
  - `[[AX-01_수납기준_공식주의]]` (`Official_Rev == Cash_Discharge_Basis`)
  - `[[AX-02_현금기준_분별_3Bucket]]` (`BANK_ACTUAL` vs `YTD_NET_CF` 착시 차단 & `D-T5` 실잔고 마지노선 경보)
  - `[[AX-03_차월잠식_조기퇴원_금지]]` (2개월 순기대치 $\Delta\text{EV}_{2\text{m}} < 0$ 기각 · 월말 중간수납 정석)
  - `[[AX-04_KT_IS_IS_NOT_핀포인트타격]]` (순항 센터 보호 · 병목 센터 정밀 교정)
  - `[[AX-05_공헌이익손실_5년기대비용_argmin]]` (변동원가 차감 공헌이익 기준 복구 대안 최적화)
  - `[[AX-06_근거기반설득_Nudge_입원전환]]` (방어적 과소입원 과잉해석 교정)
  - `[[AX-07_단일지휘권_무공백대행사슬]]` (`CEO ➔ Medical_Dir ➔ Exec_Dir`)
  - `[[AX-08_저마진_T6_원가레버리지_증폭]]` ($\text{Leverage} = 1/\text{OPM}$ · 불급 선입고 Freeze)
  - `[[AX-09_재원환자_보존법칙_주말절벽방어]]` ($N_{\text{stay}}(t+k) = N_{\text{stay}}(t) + \sum(\text{Adm} + \text{Day} - \text{Dis})$)
  - `[[AX-10_생명안전_S9_절대우선게이트]]` (`RPN < 200`이어도 `S >= 9` 또는 `UPS/O2 < Restore` 시 즉시 발령)
  - `[[AX-11_종병승격_인건비가위효과_PPA]]` (12개월 J-Curve 최저 현금 $\ge$ `Bucket-1` 검증)
  - `[[AX-12_인식론적겸손_Munger_TOO_TOUGH]]` (불확실성 과대 시 비가역 조치 보류 및 `VOI` 관측치 요청)

## 2. Symbolic Solvers & Verification Artifacts
- `[[All_Hazards_8_Physics]]`: `ransomware_emr`, `power_ats_fail`, `fire`, `medical_gas`, `flood`, `elevator`, `infection_quarantine`, `hira_claim_freeze`
- `[[Kepner_Tregoe_4_Engine]]`: `KT-SA` (생명안전 인터럽트 우선순위) · `KT-PA` (`IS/IS NOT`) · `KT-PPA` (승격 J-Curve) · `KT-DA` (`MUST` 하드게이트 $\times$ `WANT`)
- `[[Multi_Agent_Evolution_Log]]` ➔ [Evolution_Log.md](Evolution_Log.md)

---

## 3. Dynamically Crystallized Tacit Rules (`learn_tacit_rule`)
<!-- New AX-* rules ingested via CLI or API are automatically appended below -->
