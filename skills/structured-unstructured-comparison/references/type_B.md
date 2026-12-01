# 입력 유형 B (정형 파일 × 비정형 인덱스/DB)

정형 쪽: 사용자가 첨부한 스프레드시트(`sand-box` 구조 판정에서 표 데이터로 확인된 것).
비정형 쪽: 인덱스/DB (`fetch_unstructured_data` 가 매핑·키로 찾아 주는 인덱스에 등록된 문서). DB 에 정형 테이블이 없으므로 **매핑 JOIN 은 하지 않는다**. 대신 스프레드시트 키 값 ↔ 인덱스 쪽의 식별 값으로 **키 값 대응**을 한다.

## 절차

1. **정형 값 확보.** `sand-box` skill 게이트(`sand-box` 「사용할 때」)로 스프레드시트를 읽고 구조 판정(표 데이터) + 키 컬럼·키 값 추출을 한다. 정형 값의 출처는 `grid_data` 가 아니라 스프레드시트 행 값이다.
2. **매핑 식별.** `extract_target_table` 로 `TARGET_TABLE`·키 컬럼(`TARGET_KEY1~3`)을 확인한다(아래 「매핑 식별」).
3. **개수 확인.** `unstructured_data_count(target_table, query_condition)` 로 비정형 데이터 개수 확인 — 0건이면 「조기 종료 답변」(`references/answer-format.md`). 메인 skill 「2.1.1」 기준: `extract_target_table` 에서 고른 `TARGET_TABLE` + **사용자 질의의 범위 조건**(기간·시스템·부서·사업부 등)을 `query_condition`으로 넣는다. T2SQL이 없으므로 스프레드시트 전체 행 수나 키 값 리스트는 넣지 않는다.
4. **decompose_query 구성.** 스프레드시트 **키 컬럼·키 값**으로 `decompose_query` 를 구성한다(메인 skill 「decompose_query 구성 규칙」 키 값 확인만. `extract_target_key` 미호출 — 입력 유형 B 는 스프레드시트 행 자체에서 키 값을 읽으므로). **대량 행**(아래 「입력 유형 B 대량 행」 기준, 예: 데이터 행 300행 초과)이면 행 묶음마다 `index-matcher` 에 매칭 확인을 위임하고, 매칭된 키 값만으로 최종 `decompose_query` 구성한다.
5. **비정형 값 확보.** `fetch_unstructured_data` →(0건) 재호출(메인 skill 「0건일 때 재호출」).
6. **비교·검증·답변.** 메인 skill 의 「비교 규칙」과 「심화 검증」을 적용하고, `references/answer-format.md` 「답변 형식」으로 답한다.

**조기 종료:** 스프레드시트에 조건에 맞는 행이 없으면, 또는 매핑 대상 행이 없으면, 또는 문서 0건이면 「조기 종료 답변」으로 종료한다.

## 매핑 식별 (`extract_target_table` 행 선택 규칙)

`extract_target_table()` 은 매핑 테이블 전체를 돌려준다. **같은 `TARGET_TABLE`이 여러 `SUB_SYSTEM_NM` 에 매핑되어 있고, 각 행마다 `TARGET_KEY1~3` 이 다를 수 있다**(예: `TI_GRPB_DE_CONDITION` 이 "매출차감(T&C)"→키=TCMS_NO, "매출차감(Deal Sheet)(컨디션)"→키=PCONDITION_NO). 그래서 **`SUB_SYSTEM_NM` 과 `TARGET_KEY` 를 함께** 행을 골라야 한다.

- **선택 순서**:
  1. **자연어 질의 → `SUB_SYSTEM_NM` 매칭**: 질문·파일명의 업무 용어(예: "매출차감", "딜시트", "Deal Sheet", "견적요청")를 `SUB_SYSTEM_NM` 과 유사도 비교해 후보 행을 찾는다. "매출차감"이 "매출차감(T&C)", "매출차감(Deal Sheet)(EO)", "매출차감(Deal Sheet)(컨디션)", "매출차감(클레임)" 4행에 매칭되면 그 4행이 후보다.
  2. **후보 1행이면** → 그 행을 사용.
  3. **후보 여러 행이면** 스프레드시트 **열명·헤더**로 변별한다. 스프레드시트에 `PCONDITION_NO` 열이 있으면 `TARGET_KEY1 = PCONDITION_NO` 인 "매출차감(Deal Sheet)(컨디션)" 행이 확정된다. 열명이 여러 후보의 키와 공통이면 질문 문맥(예: "DealSheet", "컨디션", "T&C", "클레임")으로 더 좁힌다.
  4. **여전히 1행으로 못 정하면** 가장 신호가 강한 1행을 「가정」으로 골라 진행하거나, 진행하지 못하면 답변에서 후보 1줄로 묻는다(`references/answer-format.md` 「다시 묻기」).
- **일치하는 행이 없으면**: 질문 용어가 `SUB_SYSTEM_NM` 과 아무것도 매칭되지 않으면 「조기 종료 답변」으로 간다. "첨부 스프레드시트와 매핑된 업무가 확인되지 않아 비교하지 못했습니다"로 쓰고, 매핑 가능한 `SUB_SYSTEM_NM` 을 1~2개 예시로 안내한다.
- 리스트는 이미 전체가 있으므로 `execute_sql` 으로 매핑 테이블을 다시 조회하지 않는다.

출력 예시 (업무에 맞는 행만 발췌)

```json
[
  {"SUB_SYSTEM_NM": "견적요청(사내)", "TARGET_TABLE": "TI_BQMS840", "TARGET_KEY1": "SITE_CD", "TARGET_KEY2": "REQ_NO", "TARGET_KEY3": "REQ_SEQ"},
  {"SUB_SYSTEM_NM": "영업활동비", "TARGET_TABLE": "TI_GRPF841", "TARGET_KEY1": "SMSG_STAT_NO", "TARGET_KEY2": "STAT_NO", "TARGET_KEY3": null},
  ...
]
```

## 입력 유형 B 대량 행 (`index-matcher` 묶음 위임)

스프레드시트의 데이터 행 수가 많아 main agent 가 한 응답에서 전체 행의 키 값을 읽고 `peek_unstructured_data` 로 매칭 여부를 모두 확인하기 어려울 때(예: **데이터 행 300행 초과**), 매칭 확인을 행 묶음(chunk) 단위로 `index-matcher` 에 위임한다. 목적은 **비정형 인덱스에 매칭되는 행을 골라내는 것**(필터링)이지 판정이 아니다.

- **위임 기준**: 데이터 행 300행 초과. 300행 미만은 main agent 가 직접 키 값 확인 + `decompose_query` 구성 + `peek_unstructured_data` 1회로 한다.
- **행 묶음 나누기**: main agent 가 스프레드시트 데이터 행을 **200행짜리 묶음**으로 나눈다(마지막 묶음은 200행 미만 가능). 1000행이면 5묶음, 1500행이면 8묶음. 묶음 경계는 데이터 행 인덱스(0-based, 헤더 제외)로 정한다.
- **묶음마다 위임 prompt**: `session_id`(사용자 메시지의 원 세션 id를 그대로), `file_name`, `sheet`, `range`(`[start, end)`), `TARGET_TABLE`, `TARGET_KEY1~3`, `key_columns`(스프레드시트 열명↔키 컬럼 대응), `chunk_id`.
- **동시 위임**: 묶음마다 `project_sub_task` 로 `index-matcher` 에 독립적으로 맡긴다. 묶음끼리 의존성이 없으므로 한 응답에 여러 `project_sub_task` 를 묶어 동시 위임할 수 있다(메인 skill 「⚠️ 핵심 규칙」 "tool 한 응답에 하나만" 의 **예외** — `index-matcher` 묶음 위임만 해당).
- **반환 수집**: 묶음마다 매칭 건수, 매칭된 키 값(행 수·문서 건수), 대표 문서(`title`·`SYSTEM`), 매칭 안 된 키 값, 확인 불가 범위를 돌려받는다.
- **실패한 묶음 재위임**: 묶음 위임이 결과 없이 실패(오류·시간 초과·중단)하거나 실질 내용 없이 반환하면, 같은 위임 prompt 로 **실패한 묶음만 1회 재위임**한다(메인 skill 「Sub-agent 실패 재위임」). 정상 종료한 묶음은 다시 맡기지 않는다. 재위임도 실패하면 그 묶음을 "확인 불가(사유)"로 두고 나머지 묶음 결과로 진행하며, 실패·재시도 사실을 답변에 밝힌다.
- **최종 `decompose_query` 구성**: main agent 가 모든 묶음의 **매칭된 키 값**을 합쳐 최종 `decompose_query` 를 구성하고, `fetch_unstructured_data` 1회(0건이면 재호출 1회)로 연결 문서(원본 `content`)를 가져온다. 매칭된 키 값이 하나도 없으면 「조기 종료 답변」으로 간다. (`peek_unstructured_data` 는 존재 유무 확인용이라 원문 확보에 쓰지 않는다 — 메인 skill 「도구」.)
  - `index-matcher` 가 돌려준 매칭 키 값이므로 메인 skill 「decompose_query 구성 규칙」 7(키 값 확인)은 이미 묶음 위임 단계에서 끝난 것이다. main 은 키 값 확인을 반복하지 않는다.
  - 최종 `decompose_query` 원소가 100을 넘으면 「유효 샘플 수」(10~20건) 기준으로 우선순위가 높은(🔴 가능성 높은, 금액 큰, 최근 기간) 키 값을 골라 100개 이하로 줄이고, 줄인 사실을 「가정」에 적는다.
- **비교 대상 선별**: `fetch_unstructured_data` 로 가져온 문서(`content`)는 통상 비교 절차(비교·검증)로 간다. 비교 대상이 많으면 메인 skill 「대량의 비교 행」의 `compare-worker` 위임 기준을 따른다(`references/delegation.md`). 원문을 위임 prompt 로 전부 넘기지 못하면 `compare-worker` 가 자기 묶음의 `decompose_query` 원소로 `fetch_unstructured_data` 2회까지 확보해 판정한다(main 의 최종 1회와 별도).
- **정형 조회 재실행 금지**: `index-matcher` 위임은 입력 유형 B 의 비정형 매칭 확인만 대체한다. `extract_target_table`·`unstructured_data_count`·`sand-box` 구조 판정·값 추출은 main agent 가 이미 한 것 그대로 쓴다.

## 유효성 판정 보강

- 매핑 대상: `extract_target_table` 으로 고른 키 컬럼이 문서를 식별할 수 있는 값인지 확인.
- 문서 ↔ 정형 대응: `query_condition` 이 decompose_query 에 없는 문서는 비교에서 제외.

## 호출 횟수 (한 턴 완주)

`sand-box`(구조 판정 + 값 추출) + `extract_target_table` 1회 + `unstructured_data_count` 1회 + `fetch_unstructured_data` 1회. `extract_target_key`·매핑 JOIN·`execute_sql`·`submit_sql` 없음.

**대량 행**: 위 입력 유형 B + 행 묶음마다 `index-matcher` 위임(`project_sub_task`, 묶음 수 = ceil(행 수/200)). `index-matcher` 내부에서 `peek_unstructured_data` 가 묶음당 1~2회 호출되지만, main agent 의 `fetch_unstructured_data` 는 여전히 1회(최종)다. main 이 직접 `fetch_unstructured_data` 를 묶음마다 나누어 호출하지 않는다.