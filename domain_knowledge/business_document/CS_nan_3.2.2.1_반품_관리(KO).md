---
title: 프로세스 매뉴얼 [서비스 3.2.2.1 반품 관리]
doc_id: DOC00005594
source_file: CS_nan_3.2.2.1 반품 관리(KO).pdf
doc_no: CS_nan_3.2.2.1
source_version: 1.0
effective_from: null
effective_to: null
doc_type: process
tags: [반품 관리, Return Request, Credit, FOC, Inspection, GR, Exchange, Refurbishment]
description: 품질/서비스 사유 반품의 요청부터 보상(Credit/Exchange/Refund) 및 재고 처리(Inspection, GR, Refurbishment)까지의 전 과정과 시스템 운영 기준을 정의한다.
use_when: 반품 요청 처리 절차 문의, Credit/Exchange 보상 기준 확인, 입고(GR) 및 검사(Inspection) 기준 확인, 비고장 반품(Ship-back) 처리 방법 문의, 관련 SAP 트랜잭션 코드 확인
created_at: 2026-11-26
---

# 프로세스 매뉴얼 [서비스 3.2.2.1 반품 관리]

## 1. 핵심 요약
- 본 매뉴얼은 고객(Dealer, End-user)의 품질/서비스 사유 반품을 Credit, Exchange, Refund로 보상하는 프로세스를 정의한다.
- Return Request 생성 시 Return SO(Block)가 자동 생성되며, 승인(W/F) 완료 시 Block이 해제된다.
- 입고(GR) 전 검사(Inspection before GR) 결과에 따라 Grade가 반환되고, 이를 기준으로 입고(GR) 또는 반송(RT) 여부를 결정한다.
- 품질 반품은 100% 전수 검사를 원칙으로 하며, 검사 결과에 따라 Downgrade Posting 또는 Refurbishment(수리) 후 STO(재고 이동)로 이어진다.
- 비고장 제품(Rejected)은 Ship-Back Document를 생성하여 거래선으로 반송하며, EDI 전송이 불가하여 수동(Manual)으로 관리한다.

## 2. 주요 개념 및 정의
- **품질 반품 관리**: 고객(Dealer, End-user)이 품질/서비스 사유로 매출 취소 후 Credit, Exchange, Refund로 보상하는 행위 [p.4]
- **Credit(매출차감)**: 영업/품질 사유 거래선 반품의 특정 Billing Type 대상 (Return Billing Price 기준) [p.4]
- **FOC(교환/환불)**: ASC 또는 거래선을 통한 소비자 교환/환불 시 제품 또는 가격 보상 프로세스 [p.4]
- **NRP(No Return)**: NRP Master 등록 NRA율로 NRP 금액을 집계하는 방식 [p.4]
- **Return Request**: 반품 사유 및 보상 방법 결정 문서. Save 시 Return SO(Block) 자동 생성 [p.9, p.12, p.22]
- **Inspection before GR**: 입고(GR) 전 검사. 검사 결과 입력 시 시스템이 Grade 정보를 반환하며 이를 참조해 입고(GR) 또는 반송(RT) 여부를 결정 [p.26, p.27]
- **Goods Received (GR)**: 반품 제품의 실제 입고 처리 단계. 3PL WMS 처리 후 EDI 연동 또는 Return 시스템의 Goods Received 기능을 통해 수행 [p.28]
- **Refurbishment**: 수리된 제품의 상세 정보(Repair, Repair Type, Cost 등)를 입력하고 Posting 처리하여 완료하는 과정 [p.32-33]
- **Ship-Back Document**: Inspection 시 비고장 제품에 대한 거래선 반송을 위해 생성되는 문서. Standard Doc.가 아님 [p.41, p.42]

## 3. 핵심 지식
### 3.1 규정 및 판단 기준
- **Credit 대상 Billing Type**: YR01, YRC1, YRC2, YRD1, YRL1, YRT1, YRT2, YRT4 [p.4]
- **Credit 가격 기준**: Return Billing Price 기준. 단, Exchange/Refund Normal billing(YRT1, YRT2, YRT4)은 Billing amount 기준 [p.4]
- **FOC 처리**: Refund는 1차 Return request 없으면 2차 CGS or MAP, Exchange는 CGS or MAP [p.4]
- **현장폐기/재판매**: 사전 승인 필수(CS센터/사업부). 가격 기준 CGS or MAP. 재판매 시 SET 손실비용 추가 보상(예: 100원 SET 시 40원 추가) [p.4]
- **NRP 집계**: Billing Amount(매출) × NRA%. NRP Master 영업/품질 NRA율 기준 SB1(영업), TA1(반품) No Return으로 집계 [p.4]
- **처리 범위**: Dealer DOA/DAP만 ERP 진행, End-user(CS Return, SVC Parts, VOC)는 G-CIC 진행. 단, SRA Process는 Order desk 처리 가능 [p.9]
- **품질 반품 Inspection**: 반드시 100% 전수 검사로 실시해야 함 [p.30]
- **Exchange SO 수정 제한**: 이미 생성된 건은 내용 수정만 가능하며 재생성 불가 [p.38]
- **Credit Memo 확정 효과**: Confirm 실행 시 W/F 결제 상신되며, 승인 후 Credit Order가 생성됨 [p.40]
- **Ship-Back Document 전송 제한**: Standard Doc.가 아니므로 EDI 전송 불가, 반송 처리는 Manual 처리로 관리 [p.42]

### 3.2 업무 절차
1. **반품 요청/신청**: 거래선(이메일/전화/EP-E) 또는 소비자(ASC G-SPN → G-CIC Return request) [p.5, p.6]
2. **Return Request 생성**: Return Reason, Customer Request, Sales Org 선택 → Billing 참조 여부 결정 → Partner Info 입력 → Exchange 선택 시 Ship-to Info 입력 → Pre-Inspection 체크 → Add Row 및 Serial No 등 입력 → Save(SO Block 생성) → Submit(W/F 결재 상신) [p.9-16]
3. **Pre-Inspection 결과 입력**: ZFRSDZ8130 접속 → 대상 건 선택 → 검사결과 및 판정 입력 → Print → Save [p.15-18]
4. **Open Returns E-mail 발송**: Sales Org, E-mail Type 선택 → 대상 건 선택 → 이메일 주소 입력 → Send → OK [p.19-20]
5. **Create Outbound Delivery (DO)**: VL01N 진입 → Shipping Point, Selection Date, SO 번호 입력 → Continue → Save [p.24-25]
6. **Inspection before GR**: Sales Org, Request Date 검색 → Inspection 버튼 실행 → 검사 결과 입력 → Grade 정보 참조 → GR/RT 결정 및 입력 → Complete [p.26-27]
7. **Goods Received (GR) 진행**: ZFRSDZ8020(또는 Return 시스템 GR 기능) → Sales Org 입력 → Go → Return DO 건 선택 → GR 버튼 클릭 [p.28]
8. **GR Posting 처리**: Display된 제품, 수량, Serial no. 확인 → 실물 대조 → 이상 없을 경우 Posting / 실물 불일치 시 Return DO 수정 후 Posting [p.29-1]
9. **Inspection 진행**: Sales Org, G/R Date, Status, Request Date 검색 → Item별 실물 검사 및 결과 입력 → Posting 대상 Item 선택 후 Posting (Downgrade posting) [p.30-31]
10. **Refurbishment 진행**: Inspection Date, Status, Sales Org, Ship to Party 검색 → Refurbishment 실행 → Refurbish Date, Result 입력 → Posting [p.32-33]
11. **STO 진행**: Sales Org, Date Condition, Request Date 검색 → STO 실행 → Customer Pick-up, STO Consolidation, STO Individual, RTN Request 중 선택 [p.34-35]
12. **Exchange 진행**: Sales Organization, Created Date 검색 → Exchange SO 생성 화면 이동 → Return Request 내용 확인/수정 → Save, Submit → W/F 결재 승인 후 Block 해제 [p.36-38]
13. **Credit Memo(SRA) 조회 및 입력**: Sales Org 검색 → 해당 건(AC 또는 SW 링크) 선택 → Credit Memo 데이터 입력 → Save → Confirm (W/F 결제 상신, Credit Order 생성) [p.39-40]
14. **Return Rejection (Ship-Back) 처리**: Sales Organization 및 Date 검색 → Create Ship-Back Doc 실행 → Document 내용 확인 후 Save [p.41]
15. **Tracking Ship-back Document**: Sales Organization 및 Doc. Date 검색 → 해당 건 선택 → Display, G/I, G/R, Lost 중 실행 → G/R 실행 시 G/R Date 입력 후 Save [p.42]

### 3.3 개념·데이터 간 관계
- **Return Request와 Return SO**: Save 시 SO Block 생성, Submit 승인 시 Block 해제 [p.12]
- **Partner Info와 Collection Info**: Partner Info 입력 시 Collection Info 자동 입력 [p.14]
- **Return Status와 E-mail**: Status에 따라 11가지 E-mail format 중 하나 적용 [p.19]
- **Pre-Inspection과 Inspection before GR**: Pre-Inspection 진행 시 Inspection before GR 생략 가능 [p.26]
- **Inspection before GR과 GR/RT**: Inspection before GR 단계의 결과(Grade)가 입고(GR) 또는 반송(RT) 결정에 직접적 입력값으로 작용 [p.27]
- **3PL WMS와 EDI**: 3PL WMS 처리와 EDI 연동은 일반적 GR 경로이며, EDI 미연동 시 Return 시스템의 GR 기능이 대체 경로로 작동 [p.28]
- **Return DO와 GR**: Return DO는 GR 처리의 대상 문서이며, 실물 불일치 시 수정 대상이 됨 [p.29-1]
- **Inspection Posting과 Pre-Inspection**: Inspection Posting 완료 시 Pre-Inspection 결과가 디폴트로 조회되며 담당자 Posting 처리 시 완료됨 [p.31]
- **Refurbishment와 STO**: Refurbishment Posting 처리 시 Display STO List에서 조회 가능 [p.33]
- **G/R 완료 → Credit Memo 조회 가능**: G/R 진행 완료는 Credit Memo(SRA) 메뉴에서 조회 가능한 전제 조건 [p.39]
- **Confirm → Credit Order 생성**: Credit Memo의 Confirm 및 승인 과정은 Credit Order 생성으로 이어짐 [p.40]
- **Inspection 결과 → Ship-Back**: Inspection 결과 비고장(Rejected) 판정 시 Ship-Back Document 생성 및 Tracking 절차로 연결됨 [p.41, p.42]

## 4. 적용 상황
- 반품 요청 접수 및 Return Request 생성 시 입력 필드 및 승인 절차 확인
- Credit, Exchange, Refund 보상 방식별 가격 기준 및 Billing Type 확인
- 입고(GR) 전 검사(Inspection before GR) 및 입고(GR) 처리 기준, 실물 불일치 시 대응 방안 확인
- 품질 반품 전수 검사(Inspection) 및 등급 판정(Downgrade Posting) 절차 확인
- 수리(Refurbishment) 후 재고 이동(STO) 및 교환(Exchange) 주문서 생성 절차 확인
- 비고장 반품(Ship-back) 문서 생성 및 거래선 반송 추적 관리 방법 확인
- 관련 SAP 트랜잭션 코드(VL01N, ZFRSDZ8140, ZFRSDZ8060, ZFRSDZ8260 등) 확인

## 5. 예외 및 주의사항
- **현장폐기**: 회수 불가 시에만 적용, 사전 승인 필수 [p.4]
- **Credit 가격 예외**: YRT1, YRT2, YRT4는 Billing amount 기준 [p.4]
- **휴대폰 검사**: IMEI/ESN은 휴대폰인 경우에만 입력 [p.18]
- **Inspection 생략 조건**: Pre-Inspection 진행 시 Inspection before GR 생략 가능 [p.26]
- **DO 저장 확인**: DO 내용 확인 후 Save 실행 시 'Commercial Ret. DIO ... has been saved' 메시지 확인 필요 [p.25]
- **EDI 미연동**: EDI 연계가 되지 않은 경우에만 Return 시스템의 Goods Received 기능을 사용하여 입고 처리 [p.28]
- **실물 불일치**: 실물과 Display 내역(제품, 수량, Serial no.)이 불일치할 경우, 즉시 Posting하지 않고 Return DO를 수정한 후 Posting해야 함 [p.29-1]
- **Exchange SO 수정 제한**: Exchange SO가 이미 생성된 건은 해당 Exchange SO의 내용만 수정되며 재생성 불가 [p.38]
- **Ship-Back Document 관리 방식**: EDI 전송이 불가하므로 반드시 Manual 처리로 관리해야 함 [p.42]
- **G/R 처리 시 필수 입력**: G/R 실행 시 G/R Date 입력이 필수이며, Save 선택 시 처리 완료 [p.42]

## 6. 확인 필요 사항
- **프로그램 코드 용어 불일치**: p.6 흐름도에서 'Display Return WE status'로 표기했으나, p.8 테이블에서는 'Display Return WF status'로 표기 (코드 ZFRSDX61630 동일). 정확한 용어 불명확 [p.6, p.8]
- **Exchange 프로그램 매핑 모호**: p.6에서 '교환 S/O/D/O 생성'이 ZFRSDZ8020, ZFRSDZ8030을 호출한다고 설명했으나, p.8 테이블에서는 해당 코드가 'Display Goods Receipt List', 'Display Inspection List'로 명시되어 Exchange 생성과의 직접적 연관성 불명확 [p.6, p.8]
- **E-mail Type 매핑 불명확**: 본문 "11가지 유형"과 코드 목록(AN, RN, GR, BL, RM, R2, R3, RD, RW, EP, RC) 수치는 일치하나, "Return Request 생성"이 RC에, "Return 독촉"이 RM/R2/R3 중 어디에 해당하는지 등 코드와 상태의 1:1 매핑 관계가 명확하지 않음 [p.19]
- **화면 캡처 설명 오류**: p.19 'Send e-mail for Open Returns' 단계 설명에서 "Go 선택하여 Pre-Inspection 대상 검색"이라고 기재되어 있으나, 문맥상 'Pre-Inspection' 용어 사용이 부적절하거나 오류로 보임 [p.19]
- **빈 테이블 구조**: p.2-3, p.2-4, p.2-5, p.2-6, p.2-7, p.29-3, p.29-4, p.29-5 조각은 HTML 테이블 구조만 존재하여 텍스트 내용 추출 불가 [p.2-3, p.2-4, p.2-5, p.2-6, p.2-7, p.29-3, p.29-4, p.29-5]
- **'W/F'와 'WIF' 용어 혼용**: 절차 제목에서는 'Return WF status'로, 화면 캡처 설명에서는 'WIF Status Report'로 표기됨 [p.21-1]
- **'Model Desc.' 필드 내 예시 데이터가 비정상적으로 길게 나열되어 있음 (QLED TV 모델명 후 0370~1000까지 숫자 나열) [p.20]
- **표 데이터 불규칙성**: p.21-2 표 데이터는 WIF Doc #, Exception, Status, SO Type, Sales, D/C, Div., Sold-to-Party, Ship-to-Party, Payer, Title, Ord..., Created By 컬럼으로 구성된 테스트/샘플 데이터 목록임. 'Exception' 컬럼에 체크박스(☐, ☒) 상태가 혼재되어 있음. 'Status' 컬럼에 SW, SK, WD, AC 등 다양한 코드 존재. 'SO Type' 컬럼에 YQC1, YN01, YF01 등 다양한 코드 존재. 'Title' 컬럼에 "2020.06.02 Create ...", "test", "multi address" 등 텍스트가 불규칙하게 기재되어 있음. 'Created By' 컬럼에 KYOHUN.LEE, JOYEEON7.KII, JYOUNG7.PAR, EUNYEYA.KII 등 사용자 ID 존재. 마지막 행(1000001104)은 'Payer' 이후 컬럼 값이 잘려 있음. (조각 경계에서 잘림) [p.21-2]
- **Status 코드와 설명 불일치**: p.22 테이블에서 Status 'RL'은 'Workflow Release Error' (10684)와 'Workflow Released' (10685, 10686 등)로 서로 다른 설명을 가짐 [p.22]
- **미정의 용어**: 'Knox', 'Portal', 'SVC', 'Comm.', 'SRA', 'CRA', 'SRX', 'SRF', 'TA', 'SA', 'LA', 'TD' 등의 용어는 정의 없이 사용됨 [p.21-22]
- **조각 경계에서 잘림**: p.21 상단 테이블 일부 데이터(1000001105, SE, YQC1, Y601 등)는 이전 조각에서 이어진 것으로 보이며, 완전한 문맥이 부족함 [p.21]
- **Sales Org 예시 수치 불일치**: p.28의 캡처 설명에서는 Sales Org 예시로 '4401'을 제시했으나, p.29-1의 테이블 예시에서는 Sales Org.가 '4601'로 기재되어 있음 (예시 데이터 차이로 보이나, 동일 문서 내 수치 불일치 존재) [p.28, p.29-1]
- **화면 제목 표기 불일치**: p.28 캡처 설명에서 화면 제목이 'Display Goods Receipt List [EFP]'로 기재되었으나, 본문 및 p.29-1에서는 '[EP]'로 표기되어 있음 [p.28, p.29-1]
- **Division 값**: 예시에서 Division이 "20"으로 표시되어 있으나, Division의 정확한 의미(부서 코드, 지역 코드 등)는 이 조각에서 정의되지 않음 [p.29-2]
- **S.Loc 값**: "WC10"의 정확한 의미(창고 코드, 위치 코드 등)는 이 조각에서 정의되지 않음 [p.29-2]
- **RTN SO**: "Return Sales Order"로 추정되지만, 원문에 명시적 정의가 없음 [p.29-2]
- **S.Loc**: "Storage Location"으로 추정되지만, 원문에 명시적 정의가 없음 [p.29-2]
- **IMEI/ESN No.**: IMEI와 ESN 중 어떤 것이 적용되는지, 또는 둘 다 가능한지 불명확 [p.29-2]

## 7. 출처
- 원문: CS_nan_3.2.2.1 반품 관리(KO).pdf
- 버전: 1.0
- 주요 참조 위치: p.4 (개념/기준), p.9-16 (Return Request 생성), p.26-29 (Inspection/GR), p.30-33 (Inspection/Refurbishment), p.36-42 (Exchange/Credit/Ship-back), p.44 (PGM ID)