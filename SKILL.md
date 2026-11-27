---
name: ndb_crisis_governance_deeptwin
version: 2.0.0
description: >-
  통합 병원 위기관리 및 경영의사결정 Neurosymbolic Deep Twin 스킬 (/위기관리, /crisis-deeptwin).
  8대 물리·전산·감염 재난(BIA MAO 0h~72h, FMEA S≥9 강제게이트, UPS/산소 지속마진, 코호트 병상격리)과
  병원 경영 위기(재원보존 법칙 주말절벽, 수납기준 베이지안 예측, AX-02 현금착시 vs D-T5 실잔고 파산 분별,
  차월잠식 조기퇴원 금지, 종병승격 인건비 가위효과 PPA, 심사삭감 피드백)를 Kepner-Tregoe 4대 솔버 및
  12대 Soul 공리·5-Loop Munger 3-Basket 하네스로 결정론적 검증·처방합니다.
tags: [hospital_crisis, kepner_tregoe, fmea, bia, raci, bayesian, munger_3_basket, neurosymbolic, deep_twin]
---

# 🛡️🧠 Hospital Crisis Governance & Executive Decision Neurosymbolic Deep Twin (`v2.0.0`)

본 스킬은 **급성기 병원의 전 재난 연속성(All-Hazards BCP: 화재·정전/ATS·랜섬웨어·의료가스·침수·승강기·집단감염·청구마비)**과 **경영·수익성 위기(병상가동률 절벽·수납매출 하락·현금흐름 착시·심사삭감·종병승격 가위효과)**를 단일 **0-Dependency SQLite 심볼릭 원장 + 12대 Soul 암묵지 공리 + 5-Loop 전두엽 하네스**로 통제하는 Neurosymbolic Deep Twin 엔진입니다.

> **Strict Containment 보안 격리 설계**: 공개 저장소는 익명화된 일반 급성기 100병상 표준 프로필(`DEFAULT_HOSPITAL_PROFILE`)로 구동되며, 개별 병원의 실제 계좌잔고·원가·계절성 원장은 `.gitignore`로 격리된 로컬 `data/local_hospital_profile.json`을 통해서만 자동 로드되어 외부 유출을 0%로 차단합니다.

---

## 🏛️ 1. DUAL-CORE ✖️ 5-LOOP NEUROSYMBOLIC ARCHITECTURE

```mermaid
flowchart TD
    In["🚨 위기 징후 / 의사결정 안건 수신<br/>(병상·수납 지표 · 8대 재난 · 벤더 DA · 종병승격 PPA)"] --> L1["Loop 1: 0/1 이분법 디커플링<br/>(M=1 보존가치 vs M=0 소음·착시 분리)"]
    L1 --> L2["Loop 2: Pre-Mortem 킬 스위치<br/>(S≥9 생명안전 · MUST=0 · 실잔고<Bucket-1)"]
    L2 --> L3["Loop 3: Lollapalooza 6대 인지편향 스캔<br/>(누적수지차 착시 · 조기퇴원 잠식 · 방어적 과소입원)"]
    L3 --> L4["Loop 4: 변증법적 승화 & Munger 3-Basket<br/>(YES / NO / TOO TOUGH + VOI 관측치 요청)"]
    L4 --> L5["Loop 5: 베이지안 사후보정 & NDB 가치지수<br/>(90% 신뢰구간 · RACI 지휘사슬 명령서)"]

    subgraph "Memory Layer (SQLite WAL · crisis_deeptwin.db)"
        BIA["⏱️ BIA 10대 필수기능<br/>(MAO 0h · 0.5h · 1h ~ 72h)"]
        FMEA["⚙️ 통합 FMEA 20종<br/>(RPN≥200 ∨ S≥9 강제게이트)"]
        KT["🧭 Kepner-Tregoe 4-Solver<br/>(SA · PA IS/IS NOT · PPA · DA)"]
        TRIG["🚦 Dual Trigger 10단계<br/>(재난 D-T1~T6 × 경영 M-T1~T4)"]
    end

    L2 <--> BIA & FMEA
    L3 <--> KT & TRIG
```

---

## 📐 2. 핵심 수리 법칙 및 기호 제약식 (Symbolic Laws)

1. **현금기준 분별 및 실잔고 안전선 경보 (`AX-02` vs `D-T5`)**:
   $$\text{Action}(C_{\text{rep}}, \text{Basis}) = \begin{cases} \text{Reject Illusion } (M=0), \; C_{\text{real}} \leftarrow C_{\text{profile}} & \text{if } \text{Basis} = \text{YTD\_NET\_CF} \\ \text{Fire } \mathbf{D\text{-}T5} \text{ Insolvency Alarm } (\text{Basket}=\text{NO}) & \text{if } \text{Basis} = \text{BANK\_ACTUAL} \land C_{\text{rep}} < B_1 \\ \text{Route } \mathbf{TOO\_TOUGH} + \text{VOI} & \text{if } \text{Basis} = \text{UNKNOWN} \end{cases}$$

2. **재원환자 보존 법칙 및 차월 잠식 방지 제약식 (`AX-09` · `AX-03`)**:
   $$N_{\text{stay}}(\text{Mon}) = N_{\text{stay}}(\text{Fri}) + N_{\text{adm, plan}} + 0.5 N_{\text{dayward}} - N_{\text{dis, wknd}} - N_{\text{early}}$$
   $$\Delta\text{EV}_{2\text{m}}(N_{\text{early}}) = \Delta R_{\text{now}} - N_{\text{early}} \cdot \bar{r}_{\text{stay, next}} \cdot (1 + g_{\text{surge}}) < 0 \implies \mathbf{REJECT} \; (M=0)$$

3. **생명안전 `S≥9` 강제 게이트 및 예비전원/산소 생존 마진 (`AX-10`)**:
   $$\text{Gate}_i = \text{IMMEDIATE} \iff (\text{RPN}_i \ge 200) \lor (S_i \ge 9), \qquad M_{\text{survive}} = T_{\text{reserve}} - T_{\text{restore}} < 0 \implies \mathbf{D\text{-}T3 \; EVACUATE}$$

4. **공헌이익 손실 및 5년 기대비용 최소화 (`AX-05`)**:
   $$L_{\text{CM}}(\Delta t) = R_{\text{daily}} \cdot (1 - \mu_{\text{keep}}) \cdot (1 - r_{\text{var}}) \cdot \Delta t, \qquad a^* = \arg\min_{a \in \{1,2,3\}} \Big( C_{1\text{st}}(a) + \lambda_{5\text{yr}}(a) \cdot C_{\text{recur}}(a) \Big)$$

5. **Kepner-Tregoe `DA` 하드게이트 및 종병승격 `PPA` 가위효과 (`AX-11`)**:
   $$\text{Score}_{\text{DA}}(a) = \Big(\prod_{m \in \text{MUST}} \mathbb{I}_m(a)\Big) \cdot \max\!\Big(0, \sum_j w_j s_{a,j} - \rho \cdot \text{Risk}(a)\Big), \qquad \min_{t \in [1,12]} \text{Cash}_{\text{upgrade}}(t) \ge B_1$$

---

## 🛠️ 3. CLI 실행 명령 레퍼런스

스킬 루트 디렉터리에서 `crisis_deeptwin_agent.py`를 호출하여 결정론적 결과를 먼저 획득하십시오:

```bash
# 1) 온톨로지 DB 상태 점검
python -X utf8 crisis_deeptwin_agent.py --status

# 2) 경영·병상·유동성 위기 5-Loop 진단 (주말 병상보존 + AX-02 현금분별 + 베이지안 예측)
python -X utf8 crisis_deeptwin_agent.py --diagnose-management \
  --beds 76 --weekend-discharges 24 --planned-admissions 3 --projected-cash-rev 27.5 \
  --reported-cash 24.5 --cash-basis YTD_NET_CF

# 3) 8대 재난 BIA/FMEA/DA 시뮬레이션 (단기 45분 랜섬웨어 + 원장 부재 시 대행사슬 검증)
python -X utf8 crisis_deeptwin_agent.py --diagnose-disaster \
  --hazard ransomware_emr --downtime-hours 0.75 --ceo-absent

# 4) 종병 승격 인건비 가위효과(12개월 J-Curve) & KT-PPA 검증
python -X utf8 crisis_deeptwin_agent.py --kt-ppa-upgrade \
  --added-fixed-cost 3.8 --upgrade-capex 24.0 --beds 68

# 5) 16대 병원 위기 함정 벤치마크 & 5회차 멀티에이전트 자가발전 검증
python -X utf8 crisis_deeptwin_agent.py --benchmark
python -X utf8 crisis_deeptwin_agent.py --self-evolve

# 6) 대화형 콕핏 HTML 생성 또는 1-Click 로컬 웹 서버(127.0.0.1:8765) 구동
python -X utf8 crisis_deeptwin_agent.py --build-cockpit
python -X utf8 app/crisis_cockpit_local_app.py
```
