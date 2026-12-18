---
name: structured-unstructured-comparison
description: 정형 데이터와 비정형 데이터를 대조해 차이를 찾는 스킬이다. 비정형 쪽이 색인이면 sql-query/sand-box 로 정형을 확보하고 extract_target_key/table·unstructured_data_count·fetch_unstructured_data 로 연결 문서를 가져와 비교·검증한다. 비정형 쪽이 첨부 문서면 색인 검색 없이 첨부 문서(kb_read_pages)로 값을 확보한다. 첨부 스프레드시트는 sand-box. 네 가지 출처 조합(파일×파일, 파일×DB, DB×파일, DB×DB) 모두 지원한다.
---

# structured-unstructured-comparison

사용자 질문에 해당하는 정형 데이터와 비정형 데이터를 대조해 두 쪽의 차이를 찾아 감사 리포트로 답한다. 양쪽 출처는 각각 **파일**(첨부) 또는 **데이터베이스**이고, 네 조합의 입력 처리는 「입력 유형 결정」이 기준이다. 입력 유형을 정한 뒤 해당 입력 유형의 레퍼런스(`references/type_A.md` ~ `type_D.md`)에 있는 절차를 따른다.

- 정형 쪽 DB: `references/sql-query` 절차로 final_query·grid_data 확보. 정형 조회는 비교 대상을 찾아오는 수단이며, 조회 자체로 답하지 않는다.
- 비정형 쪽 DB(인덱스): `fetch_unstructured_data` 로 연결 문서 확보.
- 첨부 파일: `references/sand-box` 게이트(`references/sand-box` 「사용할 때」)대로 읽는다. 첨부 **스프레드시트**는 샌드박스가 기본이고, 샌드박스로 값을 못 읽으면 `kb_read_pages`·`kb_search_pages` 폴백. 스프레드시트 구조 판정에서 **문서 성격**(양식·설문·일반 문서)이면 비정형 쪽 첨부 문서로 대우한다(「입력 유형 결정」 재판정, 「가정」에 밝힘).

비교 항목은 미리 정하지 않는다. 사용자 질문을 기준으로 LLM이 정형 결과와 문서 내용을 보고 비교할 값을 찾는다. 이 skill 은 **어떻게 판정하고 어떻게 답할지**만 정하며, 답변·리포트 형식은 `references/answer-format.md` 를, sub-agent 위임(`index-matcher`·`compare-worker`)은 `references/delegation.md` 를 따른다.

## 도구

| 도구 | 입력 | 출력 |
|---|---|---|
| 정형 조회 | 사용자 질문 | final_query(입력 유형 D 는 매핑 JOIN 포함, 입력 유형 C 는 베이스 질의) + 조회 결과 |
| `extract_target_table()` | 없음 | 매핑 테이블 전체의 `SUB_SYSTEM_NM` + `TARGET_TABLE` + `TARGET_KEY1~3` 리스트 (입력 유형 B) |
| `extract_target_key(table_list)` | 베이스 질의의 테이블 목록 | 그중 매핑 대상인 테이블의 키 컬럼 목록 (입력 유형 D) |
| `fetch_unstructured_data(decompose_query)` | 테이블 + 키 값 + 조건 목록 | 연결된 문서별 파싱 결과(`content` 원본) + 메타데이터. **실제 원본 값 확인용** — 비교에 쓸 비정형 값은 이 도구로만 확보한다. main agent 는 「3.」대로 1회. 대량의 비교 행에서 `compare-worker` 는 원문을 위임 prompt 로 넘기지 못하면 자기 묶음 `decompose_query` 로 2회까지 호출한다 |
| `peek_unstructured_data(decompose_query)` | 테이블 + 키 값 + 조건 목록 | 메타데이터만 반환(원본 `content` 없음). **기본 정보 존재 유무 확인용** — 비교 값 확보에 쓰지 않는다. main agent 는 보통 사용하지 않고, `index-matcher` sub-agent(입력 유형 B 대량 행 매칭 확인)에서 주로 사용 |
| `unstructured_data_count(target_table, query_condition)` | B·D (비정형 인덱스) | 조건 범위에 맞는 행에 연결된 비정형 데이터 개수(조기 종료·규모 판단) |
| 첨부 파일 탐색 (`references/sand-box`) | 사용자가 세션에 첨부한 파일 | 파일 목록, 구조, 스프레드시트 구조 판정(정형/비정형), 뽑아 낸 값 |

- 정형 쪽 DB: 정형 조회(입력 유형 D 는 `extract_target_key` + 매핑 JOIN, 입력 유형 C 는 베이스 질의만) + (비정형 쪽 인덱스/DB 면) `unstructured_data_count` + `fetch_unstructured_data`.
- 정형 쪽 파일: `references/sand-box` + `extract_target_table`(입력 유형 B 만).
- 첨부 파일 탐색은 `references/sand-box` 게이트(`references/sand-box` 「사용할 때」)를 따른다.
- 매핑 테이블: `AIPORTAL.AI_UNS_LECAY_FILES`. SYSTEM·SUB_SYSTEM → `TARGET_TABLE`·`TARGET_KEY1~3`(대상 테이블의 키 컬럼명)·`TARGET_DT`(기준일자 컬럼) 매핑. `KEY1~3`은 첨부파일 행의 실제 키 값, `FILE_ID`·`FILE_YN`·`FILE_PATH`·`FILE_NM`은 문서 메타다. 매핑 JOIN 은 `INDEXING_RESULT = 'S'`(인덱싱 성공)인 행만 붙인다(`references/type_D.md` 「매핑 JOIN 검출」).

## 입력 유형 결정

비교의 양쪽 출처는 각각 두 가지다.
- 정형 쪽: **파일**(사용자가 올린 스프레드시트, `references/sand-box` 구조 판정에서 표 데이터로 확인된 것) 또는 **DB**.
- 비정형 쪽: **파일**(사용자가 올린 문서·이미지, 문서 성격으로 판정된 스프레드시트 포함) 또는 **인덱스/DB**(`fetch_unstructured_data` 가 매핑·키로 찾아 주는 인덱스에 등록된 문서).

### 분기 결정 (단계 1→3 순으로 입력 유형을 정한다)

쪽은 기본으로 **첨부 파일의 유무와 종류**로 정한다. 질문의 표현은 첨부 파일이 어떤 쪽에 해당하는지(역할 배정)의 신호로 쓸 수 있다 — 예: "이 엑셀이랑 견적서 pdf 비교해 줘"면 엑셀=정형 쪽, pdf=비정형 쪽. 그러나 질문 표현이 아래를 바꿀 수는 없다:

- **첨부 파일의 유무**를 지우지 못한다. "매핑된" "색인" "연결된 문서" 같은 표현만으로는 첨부 파일이 있는 세션을 입력 유형 D(인덱스)로 만들 수 없다.
- **첨부 파일의 종류·구조 판정** 결과를 뒤집지 못한다. 표현과 첨부의 실제 성격이 다르면 첨부 사실(단계 1 분류)이 우선하고, 그 차이를 「가정」·「확인 필요」에 적는다.

**입력 유형 D 하드 게이트 (위배 시 결과 무효)**: 세션에 첨부 파일이 있으면 **입력 유형 D 는 금지**다. 입력 유형을 정하기 **전에** 첨부 유무를 반드시 확인한다 — 엑셀은 `sandbox_list_files` 로, 비엑셀(pdf·doc·이미지)은 `kb_read_pages` 로. 둘 다에서 첨부가 없음을 확인해야만 입력 유형 D 를 정할 수 있다. 첨부 파일이 있는데 사용자 쿼리와 맞는 것이 하나도 없으면 입력 유형 D 로 가지 말고 「확인 필요」·범위 밖 안내로 답한다.

- **게이트 위배 시 복구**: 입력 유형 D 처리 중(매핑 JOIN, `extract_target_key`, `fetch_unstructured_data` 등) 첨부 파일 존재가 드러나면 그 즉시 입력 유형 D 를 그만두고 단계 2·3 으로 재분류한다. 첨부가 비정형 문서면 **입력 유형 C**(정형 파일이 남으면 **입력 유형 A**), 첨부가 정형 스프레드시트면 **입력 유형 B**(비정형 쪽 파일이 있으면 **입력 유형 A**)로 간다. 입력 유형 B 로 재분류되는 경우에만 인덱스 도구(`unstructured_data_count`·`fetch_unstructured_data`)를 쓰고, 재분류 전 이미 한 D 전용 호출(`extract_target_key`, 매핑 JOIN)의 결과는 버린다. 재분류 사실을 「가정」에 적는다.
- **이어하기·턴 중간 첨부**: 이어하기(이전 턴 결과 재사용)나 진행 중 턴에 **새 첨부 파일이 추가되면** 게이트를 다시 적용해 입력 유형을 재결정한다. 입력 유형이 바뀐 경우 이전 턴의 final_query · 매핑 JOIN 결과로는 진행하지 않는다.

**단계 1 — 첨부 파일 확인과 분류 (입력 유형 결정 전 필수)**

- 입력 유형을 정하기 **전에** 첨부 유무를 확인하는 것이 최우선이다. 확인 없이 입력 유형을 정하면 안 된다.
  - 엑셀(csv·tsv·xlsx·xls·xlsm·xlsb): `sandbox_list_files` 로 확인한다.
  - 비엑셀(pdf·doc·이미지 등): `kb_read_pages` 로 확인한다. `sandbox_list_files` 에 비엑셀 첨부가 안 뜨므로, 여기서 엑셀만 확인하고 끝내면 안 된다.
- 첨부 파일이 없으면 단계 2 로 가서 "없음"으로 쪽을 정한다.
- 첨부 파일이 있으면 **파일마다** 분류한다:
  - **엑셀**(csv·tsv·xlsx·xls·xlsm·xlsb): `references/sand-box` 로 구조 판정. **표 데이터** → **정형 파일**. **문서 성격**(양식·설문·일반 문서) → **비정형 파일**.
  - **비엑셀**(pdf·doc·이미지 등): **비정형 파일**(`kb_read_pages` 로 파싱 상태를 먼저 확인).
  - 엑셀 첨부 확인은 `sandbox_list_files` (엑셀만 올라온다), 비엑셀 첨부는 `kb_read_pages` 로 확인한다.
  - **여러 파일이면 사용자 쿼리에 맞는 것을 골라 비교한다.** 같은 쪽 후보가 여러 개면 쿼리의 대상·역할과 가장 맞는 1개를 「가정」으로 고르고, 고르지 못한 후보는 「확인 필요」에 적는다.

**단계 2 — 축 결정**

- **정형 축**: 정형 파일이 있으면 **파일**, 없으면 **DB**.
- **비정형 축**: 비정형 파일이 있으면 **파일**(그 파일로 값을 읽고 인덱스 검색은 하지 않는다), 없으면 **인덱스/DB**(첨부가 없어도 정상, `fetch_unstructured_data` 가 찾는다).
- DB 쪽 조회 범위는 질문의 식별자·기간·조건으로 한정하고, 특정할 수 없으면 조회 조건을 1줄로 확인한다.

**단계 3 — 입력 유형 매핑**

| 정형 ↓ / 비정형 → | **파일** | **인덱스/DB** |
|---|---|---|
| **파일** | 입력 유형 A | 입력 유형 B |
| **DB** | 입력 유형 C | 입력 유형 D |

입력 유형을 정한 뒤 아래 해당 입력 유형의 레퍼런스에 있는 절차를 따른다.

| 입력 유형 | 정형 쪽 | 비정형 쪽 | 레퍼런스 |
|---|---|---|---|
| A | 파일(첨부 스프레드시트) | 파일(첨부 문서) | `references/type_A.md` |
| B | 파일(첨부 스프레드시트) | 인덱스/DB | `references/type_B.md` |
| C | DB | 파일(첨부 문서) | `references/type_C.md` |
| D | DB | 인덱스/DB | `references/type_D.md` |

- 첨부 파일이 없으면 입력 유형 D 가 default 경로다. 입력 유형 A·B·C 는 한쪽이 첨부 파일인 경우다(단계 2). **첨부 파일이 있으면 입력 유형 D 는 정할 수 없다.**
- 첨부 엑셀 파일이 **문서 성격**(양식·설문·일반 문서)으로 구조 판정되면 비정형 쪽 파일이 되므로 입력 유형을 다시 정한다. 정형 쪽에 남은 파일이 있으면 입력 유형 A, 없으면 입력 유형 C 로 간다. 판정 근거와 출처 재결정 사실을 「가정」에 밝힌다.
- 두 쪽 모두 정형 파일로 끝나면(예: 표 데이터 엑셀만 첨부, 문서 없음)은 정형-비정형 비교가 성립하지 않아 「범위 밖」으로 안내한다.
- **매핑 도구**: 입력 유형 D(정형 DB × 인덱스)는 `extract_target_key` + 매핑 JOIN, 입력 유형 B(정형 파일 × 인덱스)는 `extract_target_table` + 키 값 대응(매핑 JOIN 없음). **입력 유형 A·C(비정형이 첨부 문서)는 매핑 도구를 쓰지 않는다**(색인과 무관, 키 값으로 직접 대응).
- 입력 유형 A·C 의 행↔문서 대응: 한 문서에 행이 여러 개 대응하면 그 행들을 함께 보고 판단하고, 대응된 문서가 없는 행은 「비교 불가(대응 문서 없음)」으로 둔다.
- 입력 유형 B·D 의 인덱스/DB 쪽 `decompose_query`: 입력 유형 D 는 매핑 JOIN 매칭 행(`FILE_ID IS NOT NULL`)의 키 값에서, 입력 유형 B 는 스프레드시트 행의 키 값에서 구성한다. 둘 다 「decompose_query 구성 규칙」의 키 값 확인을 거친다.

## 요청 유형별 처리

- **대조형**: "DB 값이 문서와 일치하는가"류 비교·검증 질문. 아래 「절차」를 따라 입력 유형별 레퍼런스로 수행한다. 입력 유형 B 의 데이터 행이 300행 초과 등 대량이면 `references/type_B.md` 「입력 유형 B 대량 행」으로 `index-matcher` 에 매칭 확인을 묶음 위임한다.
- **이어하기**: 이전 턴에 정형 조회를 마치고 비교를 계속하거나, 연결된 다른 문서를 더 대조하라는 요청. 정형 조회·매핑 JOIN 은 스킵하고 이전 턴의 final_query 와 조회 결과를 쓴다. 입력 유형별 한도는 각 type 레퍼런스의 「호출 횟수」. 이어하기 요청에 **새 첨부 파일이 포함되면** 입력 유형 D 하드 게이트를 다시 적용해 입력 유형을 재결정한다.
- **특정 기록 상세**: 이전 턴 리포트에서 특정 문서·기록의 상세를 요청한 것. 이전 턴 결과(조회 결과, `content` 에서 뽑은 값)로 답할 수 있으면 tool 호출 없이 답한다.
- **단순 조회**: 비교 없이 데이터베이스 값만 묻는 질문. `references/sql-query` 절차와 `references/sql-output-format.md` 로 답한다.
- **범위 밖**: 비정형 문서 단독 독해("이 견적서 내용 요약해 줘"), 데이터 변경 요청, 시나리오 생성·변형. 문서·SQL·비정형 도구를 쓰지 않고, 다른 skill 또는 할 수 없는 일로 안내한다.

## 절차

| # | 단계 | 내용 |
|---|---|---|
| 1 | 질문 해석 | 대상 행(기간·필터·식별자)와 비교 포인트를 정리한다. 비교 포인트가 없으면 「비교 항목 결정」 기준을 따른다. **정형 쪽·비정형 쪽의 출처를 각각 정한다**(「입력 유형 결정」). 첨부 파일은 `references/sand-box` 「사용할 때」 게이트대로 읽고, 스프레드시트 구조 판정에서 문서 성격이면 비정형 쪽 첨부 문서로 대우해 출처를 다시 정한다(「가정」에 밝힘). |
| 2 | 정형 데이터 확보 | 정형 쪽이 DB 면 「1.1」: 입력 유형 D 는 베이스 질의 → `extract_target_key` → **매핑 JOIN** → 제출, 입력 유형 C 는 베이스 질의 → 제출(매핑 JOIN 없음). 첨부 파일이면 「1.2」(`references/sand-box`, 입력 유형 B 는 `extract_target_table`). 입력 유형별 상세는 해당 type 레퍼런스. 0행·조건 미충족이면 「조기 종료 답변」(`references/answer-format.md`)으로 종료. **이어하기: skip** → 이전 턴 결과 재사용(재조회 금지). 행 수가 많으면 「대량의 비교 행」. |
| 3 | 매핑·대응 확인 | 입력 유형 D: 매핑 JOIN 으로 `FILE_ID IS NOT NULL` 인 행을 비교 대상으로 선별. 입력 유형 C: DB 행(`grid_data`) ↔ 첨부 문서 식별 값으로 **키 값 대응**. 입력 유형 B·A(정형 파일): 스프레드시트 키 값 ↔ 비정형 쪽 식별 값으로 **키 값 대응**. 입력 유형 B 는 `extract_target_table` 결과로 키 컬럼 확인, 입력 유형 A 는 열명·문서 내용으로 직접 대조(도구 없음). |
| 4 | 비정형 데이터 확보 | 비정형 쪽이 인덱스/DB 면(입력 유형 B·D) 먼저 `unstructured_data_count`(「2.1.1」)로 개수 확인 — 0건이면 「조기 종료 답변」. 그 다음 `decompose_query` 로 `fetch_unstructured_data`(0건일 때 「0건일 때 재호출」, 그래도 0건이면 종료). 첨부 파일이면 `kb_read_pages` →(실패·불안정) `references/sand-box`. |
| 5 | 테이블 구조 참조 | 입력 유형 C·D(정형 쪽 DB)면 「2.2」로 매핑 대상 테이블의 `# Schema`(컬럼·한글명·코드/참조)를 확인해 비교할 컬럼의 의미를 정한다. 입력 유형 A·B(정형 쪽 파일)는 대상이 아니다. |
| 6 | 비교·검증 | 「비교 규칙」과 「심화 검증」을 적용한다. 행 수가 많아 한 응답에서 판정이 어려우면 「대량의 비교 행」으로 `compare-worker` 에 묶음 위임한다(`references/delegation.md`). 입력 유형 B 대량 행의 매칭 확인은 `references/type_B.md` 의 `index-matcher` 묶음 위임한다. |
| 7 | 답변 | `references/answer-format.md` 「답변 형식」으로 작성한다. |

## 1. 정형 데이터 확보

정형 데이터를 확보하고, 비정형 쪽이 인덱스/DB 면 **비정형 문서가 연결된 행**을 매핑 테이블 JOIN 으로 검출해 final_query 를 만든다.

### 1.1. DB 정형 조회 (입력 유형 C·D)

베이스 질의는 입력 유형 C·D 공통으로 `references/sql-query` 절차(테이블 선택 → 그라운딩 → 작성 → `execute_sql`)로 만든다. **비정형 쪽에 따라 매핑 처리가 달라진다.**

1. **베이스 질의 작성.** `references/sql-query` 절차로 대상 테이블·조건을 정해 질의를 쓴다. SELECT 에는 ① 질문의 비교 값(금액, 일자, 거래처 등) ② 비정형 쪽과 대응할 식별 키(문서번호, 요청번호 등) ③ **(입력 유형 D 만)** 매핑 키 컬럼(`TARGET_KEY1~3` 에 해당하는 컬럼)과 기준일자 컬럼(`TARGET_DT`)을 함께 넣는다.
2. **(입력 유형 D 만) 매핑 식별.** 베이스 질의의 테이블 목록으로 `extract_target_key`(「2.1」)를 호출해 매핑 대상 테이블과 그 `TARGET_KEY1~3`·`TARGET_DT` 를 확인한다. 출력이 비어 있으면 매핑 대상이 없어 「조기 종료 답변」으로 간다. 예시와 상세는 `references/type_D.md`.
3. **(입력 유형 D 만) 매핑 JOIN.** `AIPORTAL.AI_UNS_LECAY_FILES` 에 LEFT JOIN 해 비정형 문서 존재 여부를 검출한 SQL 을 `execute_sql` 으로 실행한다. `FILE_ID IS NOT NULL` 인 행이 비정형 문서가 연결된 비교 대상이다. JOIN 골격은 `references/type_D.md` 「매핑 JOIN 검출」.
4. **제출.** final_query 를 `submit_sql` 으로 제출한다(1회). 이후 단계는 모두 이 SQL 과 그 결과(`grid_data`)를 기준으로 한다.
   - **입력 유형 D**: final_query = 매핑 JOIN 포함 SQL.
   - **입력 유형 C**: final_query = 베이스 질의 그대로(매핑 JOIN·`extract_target_key` 없음). 비정형 값은 첨부 문서에서 **키 값으로 대응**한다(절차 3).

- **입력 유형 D** 는 매핑 JOIN 포함 SQL 을 한 번에 만들어 제출하고, 베이스 질의만 제출하고 나중에 JOIN 을 붙이는 재작성은 하지 않는다.
- **입력 유형 C** 는 비정형 쪽이 첨부 문서이므로 매핑 테이블·색인과 무관하다. `extract_target_key`·매핑 JOIN·`unstructured_data_count`·`fetch_unstructured_data` 는 호출하지 않는다.
- `references/sql-query` 의 **답변 형식**(`references/sql-output-format.md`)은 적용하지 않는다. 최종 답변은 `references/answer-format.md` 「답변 형식」을 따른다.
- 비교 대상 행 수가 많으면 「대량의 비교 행」을 따른다(가능하면 유효 비정형 문건 10건 이상·20건 이하를 비교 대상, 유효 문건이 10건 미만이면 전부, 일부 샘플링이면 전체 개수와 함께 일부만 대조했음을 설명).
- 이어하기(이전 턴 결과로 비교를 계속하는 요청)는 정형 조회를 재실행하지 않고 이전 턴의 final_query 와 조회 결과를 쓴다.

### 1.2. 첨부 파일 정형 조회 (입력 유형 A·B)

`references/sand-box` 게이트(`references/sand-box` 「사용할 때」)로 스프레드시트를 읽고 구조 판정(정형/비정형)과 값 추출을 한다.

- 정형 표 데이터로 판정되면, 스프레드시트의 **키 컬럼·키 값**(문서에 식별 값으로 등장하는 것)을 확보한다.
- **정형 값의 출처**: 입력 유형 A·B 에는 `grid_data` 가 없다. 비교할 정형 값은 `references/sand-box` 가 뽑아 준 스프레드시트 행의 값(조건에 맞는 행 전체의 컬럼 값)이다. 「⚠️ 핵심 규칙」의 "정형 값 = 조회 결과"는 여기서 "정형 값 = 스프레드시트 행 값"으로 적용한다.
- DB 에 정형 테이블이 없으므로 매핑 JOIN 은 하지 않는다. 대신 스프레드시트 키 값 ↔ 비정형 쪽(입력 유형 A: 첨부 문서 / 입력 유형 B: 인덱스)의 식별 값으로 **키 값 대응**을 한다(상세는 `references/type_A.md`·`references/type_B.md`).

## 2. 비정형 매핑 정보 조회 (입력 유형 B·D)

비정형 쪽이 인덱스/DB 면 매핑 키를 확보한다. 정형 쪽 출처에 따라 도구를 고른다.

### 2.1. 매핑 식별 도구

| 도구 | 쓰는 입력 유형 | 입력 | 역할 |
|---|---|---|---|
| `extract_target_key(table_list)` | D (정형 DB × 비정형 인덱스) | 베이스 질의의 실제 테이블명 리스트(서브쿼리·CTE 포함, alias 아닌 실명) | 그중 매핑 대상인 테이블의 `TARGET_KEY1~3`·`TARGET_DT` 반환. **출력에 없는 테이블은 매핑 대상이 아니다.** 상세·예시는 `references/type_D.md`. (입력 유형 C 는 비정형이 첨부 문서라 호출하지 않음) |
| `extract_target_table()` | B (정형 파일 × 인덱스) | 없음 | 매핑 테이블 전체의 `SUB_SYSTEM_NM`·`TARGET_TABLE`·`TARGET_KEY1~3` 반환. 사용자 질의·첨부 파일 업무에 맞는 행을 골라 키 컬럼을 확인한다. 행 선택 규칙·예시는 `references/type_B.md`. (입력 유형 A 는 색인·DB 와 무관해 호출하지 않음) |
| `unstructured_data_count(target_table, query_condition)` | B·D (비정형 인덱스) | 입력 유형 B: `extract_target_table` 에서 고른 `TARGET_TABLE` + 사용자 질의의 범위 조건(기간·시스템·부서 등). 입력 유형 D: 베이스 질의의 테이블 + WHERE 조건 | 조건 범위에 연결된 비정형 문서 개수. 0건이면 `fetch_unstructured_data` 를 호출하지 않고 조기 종료한다. |

#### 2.1.1. 비정형 데이터 개수 확인 (입력 유형 B·D, `unstructured_data_count`)

비정형 쪽이 인덱스/DB 면(입력 유형 B·D), `fetch_unstructured_data` 를 호출하기 **전에** 조건 범위에 연결된 비정형 문서가 있는지 개수로 확인한다. 0건이면 `fetch_unstructured_data` 를 호출하지 않고 「조기 종료 답변」으로 간다.

- **입력 유형 D**: `extract_target_key` 로 확정한 매핑 대상 테이블의 `TARGET_TABLE`과, 베이스 질의의 WHERE 조건(필터)을 `query_condition`으로 넣는다. T2SQL에서 파싱한 조건이다.
- **입력 유형 B**: `extract_target_table` 에서 고른 `TARGET_TABLE`과, **사용자 질의의 범위 조건**(기간·시스템·부서·사업부 등)을 `query_condition`으로 넣는다. T2SQL이 없으므로 스프레드시트 전체 행 수나 키 값 리스트는 넣지 않는다.
- 결과 0건 → 「조기 종료 답변」: "조건에 맞는 기록은 비정형 문서가 연결되지 않았습니다."
- 결과 >0건 → `decompose_query` 로 `fetch_unstructured_data` 호출.

### 2.2. 테이블 구조 참조 (입력 유형 C·D, 정형 쪽이 DB 일 때만)

정형 값은 컬럼명만 주고 문서 값의 업무 의미를 주지 않는다. 문서의 값이 DB 의 어느 컬럼과 같은지, 금액이 어떤 계층인지, 코드 값의 의미가 무엇인지는 컬럼명만으론 알 수 없다. 그래서 비교 대상이 확정된 뒤, 비교에 쓰는 컬럼의 의미는 OKF 테이블 문서의 `# Schema` 에서 확인한다.

- **시점**: 「1.1」 제출 완료 후, 비교 대상이 1건 이상일 때, 「절차」 5(테이블 구조 참조)에서, 6(비교·검증) 전에 한다. 0행이면 「조기 종료 답변」으로 끝나므로 읽지 않는다.
- **대상**: 비교에 쓰는 컬럼이 있는 테이블의 `# Schema`.
  - **입력 유형 D**: `extract_target_key` 출력이 있는 매핑 대상 테이블.
  - **입력 유형 C**: 베이스 질의에 쓰인(비교 값·식별 키가 있는) 테이블.
- **경로**: 베이스 질의에서 확정한 `query_name`(`OWNER.OBJECT`)으로 찾는다. `okf/schemas/<OWNER>/tables/<OBJECT>.md`, 뷰는 `views/`.
- **읽기 범위**: `agent_studio_project_view` 로 문서를 읽되, 비교 근거로 쓰는 것은 **frontmatter(`title`, `business_area`/`business_detail`)와 `# Schema` 표**뿐이다. `# Joins`, `# T2S 힌트`, 그레인 블록은 비교에 쓰지 않는다.
- **컬럼 대응 전 정리**: `grid_data` 의 컬럼명이 alias 일 수 있다(베이스 질의의 별칭, `t.*` 전개). alias 는 베이스 질의의 원본 컬럼명으로 되돌린 뒤 `# Schema` 표의 원본 컬럼명과 대응시킨다. 매핑 대상이 2개 이상이면 같은 컬럼명이 서로 다른 테이블에 있으면 각자의 `# Schema` 에서 구분한다.
- `# Schema` 의 **컬럼, 한글명, 타입, 코드/참조, 비고**를 비교에 이렇게 쓴다:
  - 문서의 값(예: "Planned Budget")이 `grid_data` 의 어느 컬럼과 대응하는지 결정
  - 금액 계층(합계·소계·세금·수수료) 구분 — 「판정」의 금액 계층 규칙에 쓴다
  - 코드 값(상태·여부 코드의) 의미를 확인해 문서의 라벨과 의미 동일성으로 비교
- **강제 대응 금지**: 한글명만 보고 문서의 값을 특정 컬럼에 억지로 매핑하지 않는다. 문서 값이 어느 컬럼과 대응하는지 불확실하면 그 항목은 「비교 불가(컬럼 대응 불확실)」로 두고, 매핑 기준을 「가정」에 적는다.
- **이어하기**: 이전 턴에서 이 표를 이미 봤으면 재읽기 하지 않고 컨텍스트의 것을 쓴다. 이전 턴에 매핑 대상 테이블이 바뀌거나 컨텍스트에 해당 행이 없으면 읽는다.
- **호출 횟수**: 매핑 대상 테이블 1개당 `agent_studio_project_view` 1회. 매핑 대상 외 테이블 문서, 같은 테이블의 반복 읽기는 하지 않는다.
- 번들에 테이블 문서가 없으면 「테이블 문서 없음」으로 보고 비교는 값 기반으로 계속하며 「확인 필요」에 적는다. `grid_data` 의 컬럼이 `# Schema` 에 없으면 그 컬럼은 「확인 필요」로 둔다.
- PII 컬럼(비고 `PII`)은 SELECT 에 넣지 않는 규칙대로 `grid_data` 에 없으므로 비교 대상이 되지 않는다. `# Schema` 행을 인용할 때도 PII 컬럼 행은 포함하지 않는다.
- 참조는 값의 **해석**만 위한 것이다. 비교 근거 값은 여전히 `grid_data` 와 `content` 의 실제 값뿐이며(「⚠️ 핵심 규칙」의 값으로만 비교를 위배하지 않는다), 참조 결과로 final_query 나 `grid_data` 의 값을 고쳐 쓰지 않는다.

## 3. `fetch_unstructured_data(decompose_query)`

매핑 테이블에서 키 값이 일치하는 행을 찾아, 행마다 system + file_id 로 연결 문서를 조회한다. **main agent 는 한 번만 호출하고, 비교할 대상은 모두 `decompose_query` 리스트에 담는다.** 예외: 대량의 비교 행에서 `compare-worker` 로 판정을 묶음 위임할 때 원문을 prompt 로 넘기지 못하면, `compare-worker` 가 자기 묶음 원소만 담은 `decompose_query` 로 2회까지(초기 1회 + 0건 재호출 1회) 호출한다(`references/delegation.md` 「compare-worker」).

- `decompose_query`: final_query 를 테이블·키 값 단위로 분해한 리스트. final_query 에 여러 테이블이 쓰였으면 매핑 대상 테이블마다 원소를 만들어 한 리스트에 담는다.

입력 예시

```json
{
  "decompose_query": [
    {"TARGET_TABLE": "TI_BQMS840", "KEY2": "QT25102793", "QUERY_CONDITION": "{\"REQ_NO\": \"QT25102793\"}"},
    {"TARGET_TABLE": "TI_BQMS840", "KEY2": "QT2510455", "QUERY_CONDITION": "{\"REQ_NO\": \"QT2510455\"}"}
  ]
}
```

출력 예시

```json
[
  {
    "query_condition": {"REQ_NO": "QT25102793"},
    "data": {
      "_id_group": "BQMS#AZf1XQHcKkgVzuIL",
      "content": "## 1. Online Plan ... | Planned Budget: | 350000 | ... | Campaign-Period: | 16.07.2025-10.08.2025 | ...",
      "file_path_name": "/ETLDataNAS/attach_storage/BQMS/qtSQuot2/2025/07/20250711/AZf1XQHcKkgVzuIL",
      "title": "20250064_MX_Local Handy_Nina Chuba_Awareness_Q3_250710.xlsx",
      "SYSTEM": "BQMS"
    }
  },
  ...
]
```

- `query_condition`: 이 문서가 어떤 조건으로 연결됐는지. 정형 결과의 행과 대응시킬 때 쓴다.
- `content`: 구조화되지 않은 파싱 원문. 비교 값은 여기서 직접 읽어 뽑는다.
- `title`, `_id_group`, `file_path_name`: 답변에서 문서를 특정하는 근거로 쓴다.

## decompose_query 구성 규칙

비정형 쪽이 인덱스/DB 일 때(입력 유형 B·D) `decompose_query` 를 만든다.

- **입력 유형 D**: 매핑 JOIN 이 매칭한 행(`FILE_ID IS NOT NULL`)의 `grid_data` 키 값과, `extract_target_key` 결과가 주는 `TARGET_KEY1~3`(컬럼명)으로 만든다. 아래 1·2·7 포함.
- **입력 유형 B**: `extract_target_table` 결과의 `TARGET_KEY1~3` 과 스프레드시트 행의 키 값으로 만든다. `extract_target_key` 는 호출하지 않으며, 아래 3~5 와 「키 값 확인」(7)을 따른다. 1·2("WHERE 조건에서 키 뽑기")는 입력 유형 D 전용이라 입력 유형 B 에 해당하지 않는다(입력 유형 B 는 스프레드시트 행 자체에서 키 값을 읽으므로). 입력 유형 B 의 「키 값 확인」 확인 대상은 `grid_data` 가 아니라 **스프레드시트 행**이다(아래 7의 입력 유형 B 처리). **대량 행**(데이터 행 300행 초과 등, `references/type_B.md` 「입력 유형 B 대량 행」)이면 7(키 값 확인)과 매칭 확인을 `index-matcher` 묶음 위임이 대신하고, main 은 묶음에서 돌려받은 **매칭된 키 값**만으로 아래 3~5 를 적용해 최종 `decompose_query` 를 구성한다.

1. 매핑 대상 테이블만 대상으로 한다(입력 유형 D: `extract_target_key` 출력, 입력 유형 B: `extract_target_table` 에서 고른 테이블). 출력에 없는 테이블은 매핑 대상이 아니다.
2. 대상 테이블의 WHERE 조건 중 `TARGET_KEY1~3` 컬럼에 대한 조건만 뽑는다. 조건의 alias 는 실제 테이블명으로 바꿔 판단한다.
3. 키 컬럼이 `TARGET_KEYn` 이면 값을 `KEYn` 에 넣는다. **조건에 없는 키는 필드 자체를 넣지 않는다.** 한 원소 안의 KEY 들은 모두 일치해야(AND) 매칭된다.
4. `QUERY_CONDITION` 에는 넣은 키의 `{컬럼명: 값}` 을 JSON 문자열로 넣는다.
5. 값이 여러 개인 조건(`IN`, `OR` 등)은 **값마다 원소를 하나씩** 만든다. 키가 여러 개면 값 조합마다 하나씩 만든다.
6. 조건 형태(`=`, `IN`, `LIKE`, `BETWEEN` 등)는 다양하다. 정확한 키 값을 확정할 수 있는 조건만 사용하고, 확정할 수 없는 키는 넣지 않는다.
7. **키 값 확인.** 뽑은 키 값이 실제로 있는지 확인해 확정된 키만 넣는다. 확인 대상은 입력 유형마다 다르다.
   - **입력 유형 D**: 조회 결과(`grid_data`)의 해당 컬럼에 있는지. 있으면 넣고, 없으면 그 키를 뺀다(OR 조건 등으로 실제 값과 다른 값이 뽑힌 경우). 컬럼이 결과에 없어 확인할 수 없으면 그대로 넣는다.
   - **입력 유형 B**: 스프레드시트 **행**의 해당 열에 값이 있는지. 조건에 맞는 행(사용자 지정 키 값이 들어 있는 행)에 값이 있으면 넣고, 행에 해당 열·값이 없으면 그 키를 뺀다. 사용자가 질문에서 키 값을 직접 주면 그 값을 우선 쓰고, 스프레드시트에 그 값이 없는 행은 비교 대상에서 제외한다.

키 값 확인 예시

- final_query: `... FROM TI_GRPF841 WHERE STAT_NO = '0001938068' OR SMSG_STAT_NO = '0001938068'`
- 조회 결과: `SMSG_STAT_NO = 430E20250814BK000014`, `STAT_NO = 0001938068`
- 확인: SMSG_STAT_NO 에 `0001938068` 이 없음 → KEY1 제외 / STAT_NO 에 있음 → KEY2 유지

```json
[{"TARGET_TABLE": "TI_GRPF841", "KEY2": "0001938068", "QUERY_CONDITION": "{\"STAT_NO\": \"0001938068\"}"}]
```

KEY1 까지 넣으면 두 키가 모두 맞는 문서만 찾으므로 0건이 된다.

| 경우 | 처리 |
|---|---|
| 조건절에 키 컬럼이 모두 있음 | 모든 키를 넣어 호출 |
| 일부만 있음 | 있는 키만 넣어 호출 |
| 키 컬럼 조건이 없음 | 해당 테이블은 넣지 않음 |
| 매핑 대상 테이블이 아님 | 해당 테이블은 넣지 않음 |

- 판단은 **테이블마다** 한다. 넣을 테이블이 하나라도 있으면 그것만으로 호출하고, 빠진 테이블은 리포트 4.3 에 사유와 함께 적는다.
- 넣을 테이블이 하나도 없으면 호출하지 않고 `references/answer-format.md` 「조기 종료 답변」으로 답한다.

### 0건일 때 재호출

결과가 0건이고, 한 원소에 키를 2개 이상 넣었던 경우에만 **1회** 재호출한다.

- 그 원소의 키를 **하나씩만 넣은 원소들**로 나눠, 한 번의 호출에 모두 담는다.
- 키 하나만 넣은 조회가 가장 느슨한 조건이므로, 키 조합을 따로 시도할 필요는 없다.
- `QUERY_CONDITION` 에는 그 원소에 넣은 키만 쓴다. 결과의 `query_condition` 으로 어느 원소에서 찾은 문서인지 구분한다.

```json
[
  {"TARGET_TABLE": "TI_BQMS840", "KEY1": "C100", "QUERY_CONDITION": "{\"SITE_CD\": \"C100\"}"},
  {"TARGET_TABLE": "TI_BQMS840", "KEY2": "QT25102793", "QUERY_CONDITION": "{\"REQ_NO\": \"QT25102793\"}"},
  {"TARGET_TABLE": "TI_BQMS840", "KEY3": "1", "QUERY_CONDITION": "{\"REQ_SEQ\": \"1\"}"}
]
```

- 재호출로 찾은 문서는 조회 결과의 다른 값(일자, 업체 등)과 맞는 행에 대응시키고, 대응되지 않는 문서는 비교에서 제외한다.
- 재호출 후에도 0건이면 "연결된 문서를 찾지 못했습니다"로 답한다. "매핑 테이블에 등록되지 않았다"고 단정하지 않는다.

## ⚠️ 핵심 규칙 (위배 시 결과 무효)

- **첨부 파일이 있으면 입력 유형 D 금지.** 입력 유형 D (정형 DB × 비정형 인덱스, 매핑 JOIN)는 첨부 파일이 없음을 확인한 경우에만 쓸 수 있다. 확인은 엑셀 `sandbox_list_files` + 비엑셀 `kb_read_pages` 두 경로다.
- **값으로만 비교한다.** 정형 값 = final_query 조회 결과 `grid_data`(입력 유형 C·D; 입력 유형 D 는 매핑 JOIN 포함) 또는 스프레드시트 행 값(입력 유형 A·B, 「1.2」), 비정형 값 = `content`(입력 유형 B·D) 또는 첨부 문서에서 `kb_read_pages`/`references/sand-box` 로 읽은 값(입력 유형 A·C). 어느 한쪽에 없으면 "비교 불가"로 쓰고 추측으로 채우지 않는다.
- **tool 은 한 응답에 하나만.** 이전 결과를 확인한 뒤 다음을 호출한다. **예외**: 입력 유형 B 대량 행의 `index-matcher` 묶음 위임(`references/type_B.md` 「입력 유형 B 대량 행」)은 묶음끼리 의존성이 없으므로 한 응답에 여러 `project_sub_task` 를 묶어 동시 위임할 수 있다. 이 예외는 `index-matcher` 위임에만 해당하고, 다른 도구는 한 응답에 하나만이다.
- **final_query 는 편집·재작성하지 않는다.** 제출은 1회. 입력 유형 D 는 매핑 JOIN 포함 SQL, 입력 유형 C 는 베이스 질의 그대로. decompose_query 는 입력 유형 D 면 JOIN 이 매칭한 행(`FILE_ID IS NOT NULL`)의 키 값, 입력 유형 B 면 스프레드시트 행의 키 값으로 만든다(입력 유형 C·A 는 만들지 않음).
- **비정형 쪽이 인덱스/DB(입력 유형 B·D)가 아니면 `unstructured_data_count`·`fetch_unstructured_data` 를 호출하지 않는다.** 입력 유형 C·A(비정형 첨부 파일)는 색인 검색 없이 첨부 문서로 값을 읽는다.
- **매핑 대상이 없으면 `fetch_unstructured_data` 를 호출하지 않는다.** `extract_target_key`(입력 유형 D)·`extract_target_table`(입력 유형 B) 결과에 매핑 대상이 없으면 사유를 안내하고 종료한다(입력 유형 D 는 매핑 JOIN 도 붙이지 않는다).
- **충분하면 멈춘다.** 한 질의에 가능하면 유효 비정형 문건 10건 이상·20건 이하(유효 문건이 10건 미만이면 전부)만 대조하고, 일부 샘플링이면 남은 문건이 얼마나 있는지를 전체 개수와 함께 설명하고 자른다.

### 대량의 비교 행

비교할 행 수가 많으면(20행 초과) main agent가 각 행들을 직접 확인하면 안된다.
비교해야 하는 행 수가 20개를 넘어간다고 해서 main agent에서 `execute_sql` 을 여러 번 나누어 호출하지 않는다.

- `references/sql-query` 「실행」 단계의 기본 20행(`FETCH FIRST 20 ROWS ONLY`)은 T2S 모드의 표본 확인용이다. 비교 모드에서는 비교 대상 전체 행과 비교할 값(금액·일자·거래처 등)을 **한 번의 호출**로 확보하고, 20행 제한 대신 비교 대상 행 수를 쓴다.
- `decompose_query` 의 「키 값 확인」도 행마다 추가 조회로 하지 않고, 이미 확보한 결과(입력 유형 C·D 는 `grid_data`, 입력 유형 B 는 `references/sand-box` 가 뽑은 스프레드시트 행)에서 확인한다. **입력 유형 B 대량 행**(데이터 행 300행 초과 등)은 `references/type_B.md` 「입력 유형 B 대량 행」의 `index-matcher` 묶음 위임으로 키 값 확인과 매칭 확인을 처리한다(이 절의 `compare-worker` 위임은 판정 단계의 것이며, `index-matcher` 는 매칭 확인 단계의 것이다).
- **유효