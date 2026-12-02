# 중복 판별

`skills/scenario-validation/SKILL.md` 6단계(중복 판별)에서 읽는 문서다.

소명 확인 뒤 소명되지 않은 건이 있고 항목 평가까지 한 시나리오 1건이 **기존 시나리오와 뜻으로 겹치는지** 판별한다. 소명 확인에서 `EXPLAINED`·`INVALID` 가 되면 하지 않는다.

- 기존 시나리오의 **정본은 DB**(`SETADAMSUSER` 시나리오 뷰·테이블)다. 데이터 사전 md 는 참고 인덱스일 뿐이다.
- 시나리오 이름 글자가 닮았는지가 아니라 **무엇이 잘못되는지(위험 상황), 누구·무엇을 단위로 보는지(감사 대상), 어떻게 찾아내는지(탐지 방식)** 가 같은지 본다.
- 중복인지는 main 이 판정한다. 이 문서는 비교할 기존 시나리오를 모으고 세 가지를 비교하는 방법이다.

입력: 소명되지 않은 건이 있는 `scenario_name`, `scenario_sql`, 데이터 사전 대조 결과(사용 테이블·조인·코드값).

## 1. 기존 시나리오 목록 조회

```sql
SELECT SCENARIO_ID, SCENARIO_NM, SCENARIO_VER, M_CLASS, BUSINESS_TYPE_NM, SCENARIO_OUTLINE
FROM   SETADAMSUSER.V_SCN_LIST0
WHERE  DELETE_YN = 'N'
ORDER  BY ORD, SEQ
```

- `V_SCN_LIST0` 는 시나리오당 최종 버전 1행이다. 후보의 최종 버전은 여기서 받은 `SCENARIO_VER` 를 쓴다.
- `execute_sql` 은 10행까지만 돌려준다. 10행이 돌아오면 `COUNT(*)` 로 전체 건수를 보고, 2절의 업무 영역 조건(`M_CLASS`, `BUSINESS_TYPE_NM`, `SCENARIO_OUTLINE`)을 WHERE 에 더해 나눠 조회한다.
- 컬럼명은 `okf/schemas/SETADAMSUSER/views/V_SCN_LIST0.md` 의 `# Schema` 표에 있는 것만 쓴다. 표에 없는 컬럼이 있으면 빼고 조회한다.

## 2. 비교 후보 고르기 (뜻을 비교하기 전)

전체 목록에서 비교 후보를 고른다.

- 새 시나리오가 참조하는 테이블의 업무 영역과, 기존 시나리오의 `M_CLASS`·`BUSINESS_TYPE_NM`·`SCENARIO_OUTLINE` 이 가리키는 업무 영역이 겹치는 것을 고른다.
- `okf/references/scenarios.md`(시나리오 → 감사 포인트 → 참조 테이블 인덱스)가 있으면 참조 테이블이 겹치는 기존 시나리오를 먼저 확인한다. 인덱스와 DB 가 다르면 DB 를 따른다.
- 후보가 0건이면 「기존 시나리오와 겹치지 않음」으로 판정하고 「최종 판정」으로 간다.
- 후보가 많으면 업무 영역과 참조 테이블이 모두 겹치는 것부터 정렬해 상위 후보를 비교한다. 비교하지 않고 남긴 후보 수를 기록한다.

## 3. 후보의 내용 모으기 (후보당 2회 이하)

### 3-1. 단계별 개요·대상 테이블·이상 기준

```sql
SELECT SCENARIO_STEP, SCENARIO_STEP_NM, STEP_DESCRIPTION, TARGET_TABLE_NM, CNT_CRITERIA, AMT_CRITERIA
FROM   SETADAMSUSER.TN_AD_SCENARIO_LOGIC
WHERE  SCENARIO_ID = '<후보 SCENARIO_ID>' AND SCENARIO_VER = <후보 SCENARIO_VER> AND DELETE_YN = 'N'
ORDER  BY SCENARIO_STEP
```

- `STEP_SQL_BATCH`(작업 SQL, CLOB)는 SELECT 하지 않는다. 로직 요약은 `SCENARIO_STEP_NM` + `STEP_DESCRIPTION` 으로 충분하다.
- `STEP_DESCRIPTION` 이 `TN_AD_SCENARIO_LOGIC` 문서의 `# Schema` 표에 없으면 빼고 조회한다.

### 3-2. 추출 컬럼과 대상(인물/업체/법인)

```sql
SELECT SCENARIO_NM, LAST_STEP_YN, SCENARIO_STEP,
       ENTP_COL_NM, EMID_COL_NM, COM_COL_NM, SCENARIO_RESULT_TYPE_NM
FROM   SETADAMSUSER.V_SCN_INFO
WHERE  SCENARIO_ID = '<후보 SCENARIO_ID>' AND LAST_STEP_YN = 'Y'
```

- 컬럼명은 `okf/schemas/SETADAMSUSER/views/V_SCN_INFO.md` 의 `# Schema` 표에 있는 것만 쓴다.
- `ENTP_COL_NM`(업체), `EMID_COL_NM`(인물), `COM_COL_NM`(법인) 중 값이 있는 것이 그 시나리오의 대상이다.

## 4. 세 가지 비교 (후보 1건당)

| 비교 | 새 시나리오에서 보는 것 | 기존 시나리오에서 보는 것 |
|---|---|---|
| 위험 상황 | 이름 + SQL 의 WHERE·집계 조건이 가리키는 「무엇이 잘못되는가」 | `SCENARIO_NM` + `SCENARIO_OUTLINE` + 단계명·설명 + 추출 컬럼이 가리키는 상황 |
| 감사 대상 | FROM·조인 대상 테이블, 집계 단위(업체? 인물? 거래선? 건?) | 추출 컬럼의 대상(인물/업체/법인/건), `TARGET_TABLE_NM` |
| 탐지 방식 | 어떤 비교·집계·기준값·패턴으로 찾아내는가 | 단계 구성, `CNT_CRITERIA`·`AMT_CRITERIA`, 단계 설명이 가리키는 조건 |

비교마다 「같음」 / 「다름」 / 「판단 불가」 중 하나로 적고, 왜 그런지 처음 보는 사람도 알 수 있게 한 문장으로 풀어 쓴다(예: 「다름: 기존은 견적에 참여한 업체, 새 시나리오는 선정된 업체를 봄」).

### 판정

- **중복**: 세 가지 중 두 가지 이상이 「같음」.
- **중복 아님**: 「같음」이 한 가지 이하이고, 판정에 필요한 정보가 있다. 위험 상황이 같아도 감사 대상이나 탐지 방식이 분명히 다르면 중복이 아니다. 예: 같은 「특정 시점에 거래가 몰림」이라도 업체 단위와 인물 단위로 다르거나, 기준값을 거는 방식이 다르면 중복 아님.
- **정보 부족**: 기존 시나리오의 내용이 DB 에 없어(컬럼이 비어 있음, 로직 미등록) 「판단 불가」 때문에 두 가지 이상 같은지 정할 수 없다. 중복으로도 중복 아님으로도 처리하지 않고 「확인 필요」에 올린다.

## 5. 최종 판정

| 후보 비교 결과 | 결과 | 최종 판정 |
|---|---|---|
| 중복 1건 이상 | 중복 | `DUPLICATE` |
| 중복 0건, 정보 부족 1건 이상 | 중복 아님 + 확인 필요 | `UNEXPLAINED` (reason 에 「정보 부족 후보 N건 확인 필요」) |
| 모두 중복 아님, 또는 후보 0건 | 중복 아님 | `UNEXPLAINED` |

중복 대상은 중복 후보 중 「같음」이 가장 많은 1건(같으면 목록 순서가 앞선 것)으로 정하고, 출력의 판정 표 「중복 대상」에 `<SCENARIO_ID>(<SCENARIO_NM>, 같은 것: <위험 상황·감사 대상·탐지 방식 중 같은 것>)` 로 쓴다. 예: `SSA2405003(들러리 견적 업체 반복 참여, 같은 것: 위험 상황·감사 대상)`. 나머지 중복 후보는 「중복 판별」 절에만 적는다.

## 금지

- 기존 시나리오 로직에 맞추어 새 시나리오 SQL 을 다시 쓰지 않는다.
- `TN_AD_SCENARIO_LOGIC` 의 로직 본문을 실행용 SQL 로 바꾸거나 실행하지 않는다 (SELECT 조회만).
- 후보의 `SCENARIO_VER` 는 항상 `V_SCN_LIST0` 에서 받은 최종 버전만 쓴다.

## 출력에 남길 것

- 후보 목록: `SCENARIO_ID`, `SCENARIO_NM`, `M_CLASS`, 개요 요약
- 후보별 세 가지 비교 표(같음·다름·판단 불가와 이유)와 판정(중복 / 중복 아님 / 정보 부족)
- 조회 SQL 별 행 수