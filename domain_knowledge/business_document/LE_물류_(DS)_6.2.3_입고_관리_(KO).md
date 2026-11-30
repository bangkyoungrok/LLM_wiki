---
title: 프로세스 매뉴얼 [물류 6.2.3 입고 관리]
doc_id: DOC00005604
source_file: LE_물류_(DS)_6.2.3 입고 관리 (KO).pdf
doc_no: null
source_version: 1.0
effective_from: null
effective_to: null
doc_type: process
tags: [입고 관리, EWM, IDO, Serial 관리, 창고 매핑, 보너스 입고, 반품 입고]
description: DS 물류센터의 입고 유형별(일반, 보너스, 반품 등) 업무 절차, 시스템 연계(S/4 HANA EWM), Serial 관리 기준 및 창고 번호 매핑 규칙을 정의한 문서.
use_when: 물류센터 입고 업무 절차 문의, EWM Serial 관리 대상 확인, ERP-EWM 창고 번호 매핑 규칙 확인, 보너스/반품 입고 프로세스 이해, 입고 관련 T-Code 확인
created_at: 2026-11-26
---

# 프로세스 매뉴얼 [물류 6.2.3 입고 관리]

## 1. 핵심 요약
본 문서는 DS 국내/해외 생산법인 물류센터의 입고 관리 프로세스를 정의하며, 입고 유형은 일반, 생산, 구매, 창고간 이동, 출하 취소 재입고, 보너스/기타, 반품 입의로 분류된다. 시스템은 S/4 HANA EWM을 기반으로 하며, IDO(Inbound Delivery) 생성 및 적치 전략 적용이 핵심 업무이다. 보너스/기타 입고는 Legacy 연계 불가 시 백업 프로세스로 활용되며, SDC 전용으로 ERP 수불/매출 처리가 병행된다. 창고 번호는 ERP(3자리)와 EWM(4자리) 간 '0'을 붙여 채번하는 규칙을 따르며, Plant와 Storage Location은 각각 EWM의 Party Entitled to Dispose와 Stock Type으로 1:1 매핑된다.

## 2. 주요 개념 및 정의
- **IDO (Inbound Delivery)**: 입고 전달 문서 [p.9]
- **보너스/기타 입고**: Legacy 연계 불가 Case 또는 제조 시스템 Interface Issue 발생 시 긴급 대응을 위한 백업 프로세스. SDC 전용으로 ERP 통한 수불, 매출 처리 수행 [p.4, p.6]
- **반품 입고**: 고객 판매 후 RMA/Recall 제품에 대한 입고 전표 생성 후 입고 처리 [p.4]
- **EWM Serial 관리 대상**: 대상 Material에 한하여 Serial Profile이 적용되는 관리 범위 [p.8]
- **Warehouse Number**: EWM에서 4자리로 표기되는 창고 식별자. ERP의 3자리 창고 번호에 '0'을 붙여 채번 [p.11]
- **Party Entitled to Dispose**: ERP의 Plant와 1:1로 매핑되는 EWM의 비즈니스 파트너 기준 정보 [p.13]
- **Stock Type**: ERP의 Storage Location과 연결되는 EWM의 재고 유형. Plant + Storage Location 조합으로 매핑 [p.13, p.15]

## 3. 핵심 지식
### 3.1 규정 및 판단 기준
- **EWM Serial 관리 기준**:
    - DS Memory: Module 전체 품 확대, SDC 신규 적용 [p.8]
    - Plant P1M1, P6M1: Material Code 'M*', Serial Profile-MARC 'SPL', Profile-MARA 'ZDS1' [p.8]
    - Plant P1D3, P6D6, P6L6, P5D1, P5D2, P5D3: Material Type 'FERT', Serial Profile-MARC 'SPL', Profile-MARA 'ZDS1' [p.8]
    - Plant P1DC, P1DD, P1DJ: Material Type 'FERT', Material Code '*_P*', Serial Profile-MARC 'SPL', Profile-MARA 'ZDS1' [p.8]
- **창고 번호 채번**: ERP 창고 번호(3자리) + '0' = EWM 창고 번호(4자리). 예: ERP 131 → EWM 1310 [p.11]
- **반품 입고 분기 (DS)**: RMA Type 'W'는 WM 재입고, 'P', 'S'는 WM 미입고 [p.7]
- **반품 입고 (SDC)**: RMA Type 구분 없음, WM 입고 후 생산 반품 및 폐기 처리 [p.7]

### 3.2 업무 절차
1. **보너스/기타 입고 (To Be)**:
    1. 보너스 요청 담당: N-ERP(EWM)에서 보너스 생성 [p.9]
    2. 창고 담당: Knox 연동을 통한 결제 진행 [p.9]
    3. 창고 담당: Auto IDO Release [p.9]
    4. 창고 담당: N-ERP(EWM) 입고/적치 [p.9]
2. **일반 입고 (To Be)**:
    1. 제조 시스템(Simax)에서 입고 정보 전송 [p.10]
    2. S/4 HANA ECC에서 IDO 생성 및 전송 [p.10]
    3. S/4 HANA EWM에서 IDO 수신 [p.10]
    4. EWM에서 입고/적치 수행 [p.10]
3. **반품 입고**:
    1. CS/영업 담당: RMA Issue 발생 → RMA 결제 승인 → 실물 운송 [p.7]
    2. 창고 입고 담당: 실물 도착 → 입고정보 생성 → 입고 스캔 → 입고/적치 완료 (적치 전략, 저장 Bin 제안 적용) → 입고 완료 수신 [p.7]
    3. 입고/적치 확인 단계에서 생산 반품 및 폐기 처리, Return 수불생성 및 매출 차감 처리 병행 [p.7]
4. **주요 T-Code**:
    - 보너스 입고 생성: `ZLEF53024` [p.16]
    - 입고 확인 및 적치: `ZLEF53310` [p.16]
    - PO기반 입고 정보 생성: `ZLEF53320` [p.16]
    - 일반입고 정보 확인: `ZRLEF52010` [p.16]
    - 반품 입고 전표 생성 (RMA): `SAPMZLEF53070` [p.16]
    - 반품 입고 전표 생성 (Recall): `SAPMZLEF53100` [p.16]

### 3.3 개념·데이터 간 관계
- **ERP-EWM 창고 매핑**:
    - ERP Plant ↔ EWM Party Entitled to Dispose (1:1 Mapping) [p.13]
    - ERP Storage Location ↔ EWM Stock Type (Plant + SLoc 조합별 Avail Group 매핑) [p.15]
    - Outbound Delivery에서 ECC 'Warehouse No.'(131)는 EWM 'Whse No.'(1310)로 변환 [p.12]
- **시스템 연계 변화 (As Is → To Be)**:
    - 보너스 입고: Knox/G-ERP(ECC) 기반 → N-ERP(EWM) 기반 (Knox 연동 결제, Auto IDO Release) [p.9]
    - 입고 예정 정보: Simax → R/3 ECC → 입고/적치 → Simax → S/4 HANA ECC(IDO 생성) → S/4 HANA EWM(IDO 수신) → 입고/적치 [p.10]

## 4. 적용 상황
- 물류센터 입고 업무 수행 시 적용할 시스템(T-Code) 및 절차 확인
- EWM Serial 관리 대상 Material 및 Plant 범위 확인
- ERP와 EWM 간 창고 번호, Plant, Storage Location 매핑 관계 해석
- 보너스 입고 또는 반품 입고 발생 시 처리 프로세스 및 담당 주체 확인
- S/4 HANA 도입에 따른 입고 정보 생성 및 전송 경로 변경 사항 이해

## 5. 예외 및 주의사항
- **보너스/기타 입고**: 제조 시스템 Interface Issue 발생 시 긴급 대응을 위한 백업 프로세스이며, SDC 전용으로 ERP 통한 수불, 매출 처리가 병행됨 [p.4, p.6]
- **DS 반품 입고**: RMA Type에 따라 WM 입고 여부가 달라짐 (W: 입고, P/S: 미입고) [p.7]
- **창고 번호 표기**: ECC 영역은 3자리, EWM 영역은 4자리로 표기 및 업무 수행해야 함 [p.12]
- **S/4 HANA 변경**: ERP Plant와 EWM 연결 방식이 기존 방식에서 Business Partner 정보 등록 방식으로 변경됨 [p.14]

## 6. 확인 필요 사항
- **T-Code 오타 가능성**: '일반입고 정보 확인 및 적치'의 T-Code `ZRLEF52010`은 다른 T-Code들의 `ZLEF...` 패턴과 다름. 오타 여부 확인 필요 [p.16]
- **매핑 테이블 표기 불일치**: p.15 매핑 테이블의 'Disposal' 열 값이 'OPIM1'로 표기되었으나, p.13, p.14에서는 '0P1M1'(숫자 0)로 표기됨. 정확한 표기 확인 필요 [p.13, p.14, p.15]
- **주소 불일치**: p.15 매핑 테이블에서 P1S1/FC11의 Disposal 주소가 'Asan-City, 111-111'로, P1M1 관련 항목은 'Asan-City 336-711'로 표기되어 주소 형식 및 번호가 다름 [p.15]
- **절차 번호 중복/누락**: p.16에서 'PO기반 입고 확인 및 적치', '일반입고 정보 확인 및 적치', '일반입고 확인 및 적치'가 모두 No 1-3으로 표기되어 절차 구분 모호하며, 'PO기반 입고 정보 생성' 행의 Step 값이 비어 있음 [p.16]

## 7. 출처
- 원문: LE_물류_(DS)_6.2.3 입고 관리 (KO).pdf
- 버전: 1.0
- 주요 참조 위치: p.4 (개념 정의), p.6-7 (입고 프로세스), p.8 (Serial 관리), p.9-10 (To Be 프로세스), p.11-15 (창고 매핑), p.16 (T-Code)