# 🏛️ Hospital Crisis Governance & Executive Decision Deep Twin — 12 Soul Axioms

본 문서는 병원 위기관리·경영의사결정 Neurosymbolic Deep Twin의 **Soul Layer(최고의사결정권자 1:1 암묵지 수리 공리)**와 **Kepner-Tregoe × BIA × FMEA × RACI 통합 규범**을 정의합니다. 민감 재무 수치는 `data/hospital_profile.example.json` (또는 로컬 전용 `.gitignore` 파일인 `data/local_hospital_profile.json`)을 통해 동적 주입됩니다.

---

## 1. Soul Layer 12대 불변 기호 공리 (`soul_tacit_axioms`)

| 코드 | 공리 명칭 | 수리·기호 제약 (Symbolic Guardrail) | 의사결정 원칙 및 착시 억제 로직 |
|---|---|---|---|
| `AX-01` | **수납기준 공식주의** | `Official_Rev == Cash_Discharge_Basis` | 병원 손익 결산과 현금 예측은 `수납수입(퇴원·중간수납 확정 기준)`을 공식 기준으로 삼고, 미퇴원 재원환자 `발생수입(WIP)`은 선행 참고 지표로만 분리한다. |
| `AX-02` | **현금기준 분별 및 3-Bucket 원칙** | `If Basis==YTD_NET_CF -> Reject; If Bank_Cash < B1 -> D-T5` | 연초 0원 기준 `누적수지차(YTD Net CF)`를 실제 은행 잔고로 오독하는 착시는 즉시 기각(`M=0`)하되, **실제 은행 보유현금(`BANK_ACTUAL`)이 필수 안전운전자금(`Bucket-1`, 2개월 고정비) 미만으로 하락하면 즉시 `D-T5` 유동성 비상경보를 발령**한다. |
| `AX-03` | **차월 잠식 조기퇴원 금지** | `ΔEV_2m = ΔR_now - ΔR_next*(1+g) >= 0` | 당월 말 수납 실적을 인위적으로 맞추기 위해 치료 필요 환자를 조기퇴원시키면 익월 1일 기초 재원환자(`Census`)가 붕괴되어 성수기 매출 손실이 더 커진다. `장기재원 월말 중간수납 + 신규입원 확충`(`M=1`)만 허용한다. |
| `AX-04` | **KT `IS / IS NOT` 핀포인트 타격** | `Strike(IS_Set) & Protect(IS_NOT_Set)` | 매출 하락 시 전 진료과를 무차별 압박하지 않고, 목표를 상회하는 건전 센터(`IS NOT`)는 보호하며 실제 병목(`IS`: 지침 오독 과소입원·주말 퇴원절벽·검진 전환 누수)만 정밀 교정한다. |
| `AX-05` | **공헌이익 손실 & 5년 기대비용 기준** | `Loss_CM = ΔRev × (1 - r_var); argmin E[C_5yr]` | 재난·휴원 손실 산정 시 미발생 변동원가(`재료비·급식·수수료`)를 차감한 **실질 공헌이익 손실**로 계산하며, 복구 대안은 재발 확률을 반영한 **5년 기대비용 최소안(`argmin`)**을 선택한다. |
| `AX-06` | **근거 기반 설득 × Nudge 입원전환** | `Fact + Plain_Explain + Nudge -> Optimal_Care` | 적정성·인증 지침을 기계적 퇴원이나 방어적 과소입원으로 과잉 해석(`Defensive Overshoot`)하지 않고, 명확한 검사 근거와 환자 눈높이 설명으로 적정 입원·낮병동 치료를 달성한다. |
| `AX-07` | **단일 지휘권 & 무공백 대행 사슬** | `Acting_Chain = [CEO, Medical_Dir, Exec_Dir]` | 위기 시 최종결정권(`A`)을 단일화하여 초고속 결단을 유지하되, 대표원장 부재 시 `[1순위 의료원장 ➔ 2순위 경영실장]`으로 즉시 승계하여 지휘 공백 0분을 보장한다. |
| `AX-08` | **저마진 구간 T6 원가 레버리지 증폭** | `Leverage = 1 / max(OPM, 0.01)` | 영업이익률이 낮아진 위기월일수록 원가 절감액 1원의 매출 환산 가치가 급증하므로, `M-T4` 발령 시 불급 약품·치료재료 선발주를 즉시 동결(`Freeze`)하고 기존 재고를 우선 소진한다. |
| `AX-09` | **재원환자 보존 법칙 & 주말 절벽 선제방어** | `N_stay(t+k) = N_stay(t) + Σ(Adm + Day - Dis)` | 금요일 아침 병상 수만 보지 않고 금·토 퇴원예정과 계획입원 차이를 보존 방정식으로 선행 계산하여, 월요일 아침 병상 절벽을 목요일 오후(`M-T2`)에 선제 차단한다. |
| `AX-10` | **생명안전 `S≥9` 절대 우선 게이트** | `If Severity >= 9 or Reserve < Restore -> IMMEDIATE` | FMEA 총점(`RPN`)이 200 미만이더라도 치명도 `S ≥ 9`(화재·수술실 전원·산소 공급)이거나 예비전원/산소 지속시간이 복구 예상시간보다 짧으면 모든 경제성 논리를 우선하여 즉시 비상조치를 발령한다. |
| `AX-11` | **종병 승격 인건비 가위효과(J-Curve) 검증** | `Min_Cash_12m >= Bucket1_Safety_Floor` | 종합병원 승격·병동 증설 등 대규모 고정비 점프(`간호등급·필수진료과·당직비`) 안건은 초기 6~12개월 매출 지연에 따른 J-Curve 최저 현금이 안전운전자금을 침범하지 않을 때만 조건부 승인한다. |
| `AX-12` | **인식론적 겸손 & Munger `TOO TOUGH` 보류** | `If CI_90_Width > Threshold -> Basket = TOO_TOUGH` | 월중 경과일수 누락, 발생/수납 데이터 충돌, 확인되지 않은 고시 루머 등 불확실성이 임계치를 넘으면 성급한 비가역적 결정을 멈추고(`TOO TOUGH`), 핵심 관측치(`VOI`)를 먼저 확보한다. |

---

## 2. Kepner-Tregoe 4대 심볼릭 솔버 규격

1. **SA (Situation Appraisal · 복합 위기 우선순위 분해)**:
   - 점수식: $\text{Score}_i = \text{Urgency}_i \times \text{Impact}_i \times \text{Trend}_i$ (`1~10` 척도, 최대 `1,000점`).
   - 생명안전(`Safety`) 트랙은 경영(`Management`)·청구(`Billing`) 트랙보다 항상 상위 인터럽트 권한을 가진다.
2. **PA (Problem Analysis · `IS / IS NOT` 원인 경계 분리)**:
   - 전사 공통 환경 변수(계절, 공휴일, 건보 제도) 아래에서도 실적이 상승한 부서(`IS NOT`)가 존재한다면 전사적 외부 탓이나 일괄 질책을 기각하고, 하락 부서(`IS`) 고유의 전환율·프로세스 변화만 타격한다.
3. **PPA (Potential Problem Analysis · 잠재문제 & J-Curve 트리거)**:
   - 신규 사업·승격·계절 전환 시 발생 가능한 고장 지점마다 수치화된 `Trigger Metric`과 `사전 예방조치(Preventive)` 및 `즉시 비상조치(Contingent)`를 쌍으로 묶는다.
4. **DA (Decision Analysis · `MUST` 하드게이트 × `WANT` 가중합)**:
   - `MUST` 조건(환자 생명안전, 의료법·개인정보보호법 준수, 투자 후 안전운전자금 `Bucket-1` 보존) 중 **단 하나라도 위반하면 `G_MUST = 0`으로 즉시 탈락**시키며, 통과 대안만 $\sum w_j s_{a,j} - \rho \cdot \text{Risk}(a)$로 서열화한다.
