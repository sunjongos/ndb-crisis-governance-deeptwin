---
description: 병원 통합 위기관리(8대 재난·전산마비·감염격리) 및 경영의사결정(병상절벽·수납예측·현금착시·종병승격·KT 솔버) Neurosymbolic Deep Twin 실행 워크플로우 (/위기관리, /crisis-deeptwin)
---

# 🛡️ `/crisis-deeptwin` (`/위기관리`) 실행 프로토콜

1. **좌뇌 심볼릭 팩트 선제 수집 (Mandatory Pre-Execution)**
   - 경영/병상/현금 위기 질의 시:
     ```powershell
     python -X utf8 crisis_deeptwin_agent.py --diagnose-management --beds <재원병상> --weekend-discharges <주말퇴원> --planned-admissions <계획입원> --projected-cash-rev <예상수납억> --reported-cash <현금억> --cash-basis <BANK_ACTUAL|YTD_NET_CF>
     ```
   - 8대 재난/전산/감염 위기 질의 시:
     ```powershell
     python -X utf8 crisis_deeptwin_agent.py --diagnose-disaster --hazard <재난코드> --downtime-hours <중단시간>
     ```
   - 종합병원 승격 / 대규모 CAPEX 검토 시:
     ```powershell
     python -X utf8 crisis_deeptwin_agent.py --kt-ppa-upgrade --added-fixed-cost <추가고정비억> --upgrade-capex <투자비억> --beds <평균재원>
     ```

2. **JEV 3초 직관 브리핑 선제 제시**
   - 모든 응답 최상단에 **`M=1` (실행할 핵심 행동)**, **`M=0` (기각할 착시·위험 행동)**, **`Munger 3-Basket` (`YES` / `NO` / `TOO TOUGH`)**, **결정 신뢰도 지표**를 3초 안에 파악할 수 있도록 요약 보고한다.

3. **대화형 콕핏 대시보드 갱신**
   - 필요 시 `python -X utf8 crisis_deeptwin_agent.py --build-cockpit` 또는 `launch_crisis_cockpit.bat`을 통해 실시간 시뮬레이터 UI를 제공한다.
