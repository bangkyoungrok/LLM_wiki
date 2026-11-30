---
title: 프로세스 매뉴얼 [물류 6.2.5 출고 관리]
doc_id: DOC00005605
source_file: LE_물류_(DS)_6.2.5 출고 관리 (KO).pdf
doc_no: null
source_version: 1.0
effective_from: null
effective_to: null
doc_type: process
tags: [출고 관리, DS 자동창고, DS 수동창고, SDC, VMI, TU, Work Center, LED 포장]
description: DS(반도체/LED) 및 SDC, VMI 환경에서의 출고 프로세스 정의, 업무 절차, 시스템(T-Code) 연계 및 포장 구조 기준을 설명한다.
use_when: 출고 업무 절차 확인, T-Code 및 시스템 연계 이해, LED 포장 구조 및 Repacking 기준 확인, TU(Truck Unit) 생성 및 상차 검수 프로세스 이해, 생산 반품 및 폐기 처리 기준 확인
created_at: 2026-11-26
---

# 프로세스 매뉴얼 [물류 6.2.5 출고 관리]

## 1. 핵심 요약
본 문서는 물류센터(물류 6.2.5)의 출고 관리 프로세스를 정의하며, DS(반도체/LED) 자동/수동창고, SDC, VMI, Cross Docking 등 다양한 출고 유형을 다룬다. DS 수동창고(특히 LED)는 N-ERP(SD, EWM, TM, MM, LE) 모듈 간 연계를 통해 DO 생성부터 Billing, W/H 출하까지 전 과정을 처리한다. LED 제품의 경우 Box Level에서 Pallet/Outer 구조를 추가하여 Picking 및 Repacking 작업을 상위 단위(Pallet/Outer)로 간소화할 수 있다. SDC 출고는 TM의 Planning 내역을 EWM으로 전송받아 Handling Unit(HU) 지정 출고 방식으로 진행되며, Knox 결제 완료 후 출고 처리가 이루어진다.

## 2. 주요 개념 및 정의
- **생산으로 반품**: 생산지로부터 입고된 제품이나 고객 출하 후 반품(RMA/Recall)된 재고를 재작업, Test, 검사, Scrap을 위해 생산지로 인계하는 프로세스 [p.4]
- **일반 출고**: 고객으로 출하지시(DO) 접수 후 창고 내 재고 출고 작업을 거쳐 고객으로 배송하는 프로세스 [p.4]
- **DS 자동창고 출고**: 물류 자동화 설비와 연계 실행되는 출고 프로세스 (반도체) [p.7]
- **DS 수동창고 출고**: 물류 자동화 설비 연계 없이 작업자 Handling에 의해 실행되는 출고 프로세스 [p.8]
- **SDC 창고 출고**: TM-EWM 연계하여 TM에서 Planning한 출고 내역을 EWM으로 전송받아 계획 기반 출고 작업을 진행하는 방식 [p.10]
- **VMI 출고**: VMI 재고를 조회하고 출고 대상을 선택해 Good Issue 처리를 진행하는 프로세스 [p.11]
- **Work Center**: 기존 Work Station 용어에서 변경된 용어로, Picking 작업 등을 위한 작업 지점 [p.15]
- **TU (Truck Unit)**: 입·출문 관리를 위한 차량 생성 및 상차 검수를 위해 Delivery를 Assign하는 프로세스 [p.19]
- **LED 포장 구조**: PKG 제품 및 BLM 제품으로 구분되는 포장 구조 정보 [p.22]

## 3. 핵심 지식

### 3.1 규정 및 판단 기준
- **생산 반품 (MEM/LED)**: Outgoing Type(Return) 선택 시 Entitled(Plant) 및 Storage Location 지정 필수. 반품 정보(R_ID, Error Type, Reason) 및 Product 정보 입력 후 Order 생성 [p.12]
- **생산 반품/폐기 (SDC/FDRY/SLIS)**: 100% Handling Unit 지정하여 출고 Delivery 생성. SDC의 경우 Knox 메모 결제 완료 후 N-ERP에 결제 기능 구현 및 출고 처리 진행 [p.13, p.14]
- **DS 수동창고 출고 (LED)**: Box Level에서 상위 포장 구조(Pallet/Outer) 추가로 System 작업 간소화. Picking, Repacking 작업을 Pallet/Outer 단위로 실행 가능 [p.17]
- **DS 수동창고 출고 (SDC)**: 100% Handling Unit 지정 출고 방식 적용. 창고 작업자는 지정된 HU가 보관된 Storage Bin에서 출고 처리 수행 [p.21]
- **PKG 제품 Repacking**: Outer-Box-Lot 3단 Box 구조의 PKG 제품만 ZLEG53045 프로그램으로 Repacking 실행 [p.18]

### 3.2 업무 절차
1. **DS 수동창고 출고 [LED] 업무 흐름** (N-ERP 모듈 연계):
   1. N-ERP(SD): DO 생성
   2. N-ERP(LE): Batch Assign
   3. N-ERP(EWM): DO 수신, Picking Start, Work Sheet 출력, Picking Packing
   4. N-ERP(EWM): Weight/Volume 입력, Label 출력(Shipping/Custom), TU 생성, 상차 검수
   5. N-ERP(TM): FB 생성
   6. N-ERP(MM): ED 생성 및 통관
   7. N-ERP(EWM): 상차 내역 발행
   8. N-ERP(TM): BL 입력
   9. N-ERP(LE): Good Issue
   10. N-ERP(SD): Billing
   11. N-ERP(EWM): W/H 출하 [p.9]
2. **SDC 창고 출고**: TM에서 Planning한 출고 내역을 EWM으로 전송 → Handling Unit 지정 출고로 Auto Picking 작업 지시 생성 → 공장 내 Yard 기능을 통한 차량 입,출문 관리 [p.10]
3. **VMI 출고**: VMI 출고 요청 접수 → VMI 재고 조회 → 출고 대상 선택 → Good Issue → 출고 완료 [p.11]
4. **DS 수동창고 출고 (LED - Repacking)**: ZLEG53045 실행 → Delivery 기준 Picking된 제품 확인 → Repacking 실행 [p.18]
5. **DS 수동창고 출고 (TU)**: Car Allocation(ZLEG54110)에서 차량 생성/조회 → Delivery Assign [p.19]
6. **DS 수동창고 출고 (SDC)**: 상차 지시(Load Instruction) 수신 → TU(Transportation Unit) 자동 생성 → 생성된 TU에 상차 작업할 Delivery 정보 자동 Assign [p.21]

### 3.3 개념·데이터 간 관계
- **Work Station과 Work Center**: Work Station 용어가 Work Center로 변경됨. Work Center 변경 시 목록 및 Description 제공 [p.15]
- **Knox 결제와 출고 처리 (SDC)**: Knox 메모 결제 완료 후 N-ERP에 결제 기능이 구현되며, 이후 출고 처리가 진행됨 [p.13]
- **포장 구조와 작업 단위 (LED)**: Box Level에서 Pallet/Outer 구조 추가로 Picking, Repacking 작업이 Pallet/Outer 단위로 실행 가능해짐 [p.17]
- **Transportation Management와 TU (SDC)**: Transportation Management에서 생성된 Freight Order를 통해 상차 작업용 차량 정보(TU)가 자동 생성됨 [p.21]
- **Item과 Pack.Mat.**: Item 코드(예: LED617LP13-1)는 Pack.Mat.(예: BOX-S)와 Product(예: BOX-S)와 연관되어 있음 [p.22]

## 4. 적용 상황
- DS 수동창고(LED) 출고 시 T-Code 및 시스템 연계 절차 확인
- SDC 출고 시 Knox 결제 및 Handling Unit 지정 기준 확인
- LED 제품 포장 구조(PKG/BLM) 및 Repacking 가능 조건 판단
- TU(Truck Unit) 생성 및 상차 검수 프로세스 이해
- 생산 반품 및 폐기 처리 시 필요한 입력 정보 및 조건 확인

## 5. 예외 및 주의사항
- **Cross Docking**: 업무 리스트에 포함되었으나, 해당 문서 내에서 상세 정의나 절차 설명이 없음 [p.6]
- **Work Center 변경**: 변경 작업 시 목록 및 Description이 제공됨 [p.15]
- **PKG 제품 Repacking**: Outer-Box-Lot 3단 Box 구조의 PKG 제품만 ZLEG53045 프로그램으로 Repacking 실행 가능 [p.18]
- **T-Code 명명 규칙**: 절차 목록에서 'ZLLEG' 또는 'ZLLEC'으로 시작하는 코드와 'ZLEG'으로 시작하는 코드가 혼재되어 있어 명명 규칙의 일관성이 불분명함 [p.23]

## 6. 확인 필요 사항
- **업무 리스트 번호 오류**: p.6에서 "6.2.5.1.1 일반 출고"로 표기되었으나, p.4의 Process Level에서는 일반 출고가 "6.2.5.1.2"로 정의되어 있음. p.7, p.8, p.9, p.10에서도 "6.2.5.1.1 일반 출고"로 표기되어 번호 체계가 혼재되어 있음 [p.4, p.6, p.7, p.8, p.9, p.10]
- **BLM 제품 내용**: "## [BLM 제품]" 제목만 존재하고 실제 데이터나 설명이 없어 내용 불명확 (조각 경계에서 잘림) [p.22]
- **중복된 Section/Bin/HU/Item 값**: `55INCH.32281`이 두 번 등장하며, 각각 다른 Product(`SMTD550BUP211`, `SMTD550BUP212`)와 연결되어 있음. 동일한 Item 코드가 서로 다른 Product를 가지는 것이 의도된 것인지 불명확 [p.22-2]
- **빈 셀 및 테이블 구조**: p.22-22-2 테이블의 1, 2열은 모든 행에서 비어 있으며, 해당 열의 용도나 데이터가 누락된 것인지 불명확. 또한 `Total Section`이라는 텍스트가 3번째 열에 위치하나, 이에 대한 수치나 설명이 없음 [p.22, p.22-2]
- **HTML 테이블 구조**: p.2-3, p.2-4, p.2-5, p.2-6, p.2-7, p.2-8 조각은 HTML 테이블 구조(`<tr>`, `<td>`)만 포함되어 있으며, 실제 텍스트 내용(수치, 용어, 규정 등)이 전혀 존재하지 않음 [p.2-3, p.2-4, p.2-5, p.2-6, p.2-7, p.2-8]
- **TU, FO, GI Zone, WT 용어**: 'TU', 'FO', 'GI Zone', 'WT' 등의 용어가 정의 없이 절차명에 사용됨 [p.23]
- **Shipping Label 출력 중복**: 절차 목록에서 'Shipping Label 출력' 단계가 No 7번으로 두 번 중복 기재되어 있음 (T-Code: ZRLEG53400 및 ZLLEG53800) [p.24]
- **절차 번호 누락**: 절차 번호가 7번 이후 9번으로 건너뛰어 8번이 누락되어 있음 [p.24]

## 7. 출처
- 원문: LE_물류_(DS)_6.2.5 출고 관리 (KO).pdf
- 버전: 1.0
- 주요 참조 위치: p.4, p.7-11, p.12-14, p.15-22, p.23-25