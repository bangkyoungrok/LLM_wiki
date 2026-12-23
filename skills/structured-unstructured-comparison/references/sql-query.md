# SQL 조회 (sql-query)

질문의 표현을 테이블·컬럼·값·조인에 연결하고(그라운딩), SQL 을 작성해 데이터베이스를 조회하는 절차다. 테이블과 컬럼 이름은 OKF 테이블 문서에서 복사만 하고, 확정하지 못한 표현은 모호 후보나 미연결 표현으로 남긴다. OKF 문서 링크(`/schemas/...`)는 앞에 `okf` 를 붙여 읽는다.

## 절차

0. 테이블 선택: 아래 「테이블 선택」절 대로 쓸 테이블을 고른다. 「테이블 선택」 3의 후보 확인 위임 기준에 해당하면 후보 확인을 `term-grounding` 에 맡기고, 돌려받은 테이블 정보 카드로 직접 고른 뒤 3단계로 간다(위임 형식은 `references/delegation.md`).
1. 테이블·컬럼 확정(schema linking): 「테이블 선택」에서 고른 테이블의 문서(`okf/schemas/<OWNER>/tables/<TABLE>.md`, 뷰는 `views/`. 이미 읽었으면 다시 읽지 않는다)에서 질문의 대상, 지표, 기간, 조건, 구분을 가리키는 표현마다 `# Schema` 의 컬럼명과 한글명에서 컬럼을 찾고(질문의 표현이 그대로 없으면 같은 뜻의 컬럼을 넓게 찾는다), 아래 「테이블 문서 읽는 법」으로 처리한다. 비슷한 질문이 `okf/t2s/examples/` 나 `okf/references/scenarios.md` 에 있으면 그 사용 테이블과 조건을 참고 예시로 삼는다.
2. 조인 확정: 여러 테이블이면 테이블 문서의 `# Joins` 절에서 조인 문서를 열어 조건을 정하고, 문서가 없으면 아래 「조인」 절의 2단계 검증을 `execute_sql` 으로 한다.
3. 값 확인(value linking): 질문에 나온 값(코드, 번호, 이름, 상태)이 어느 컬럼 값인지, 코드인지 한글 라벨인지 테이블 문서(`# T2S 힌트`, 코드/참조 열)와 `okf/codes/` 문서, `okf/references/code-value-samples.md` 로 정해지지 않으면 `execute_sql` 으로 조회해 확인한다(아래 값 확인 SQL 예시).
4. 작성: 작성 규칙에 따라 질문에 답하는 SQL 한 개를 쓴다.
5. 실행: `execute_sql` 의 `url` 에 접속 URL 을, `sql` 에 SQL 을 넣어 실행한다.
6. 결과 판정: 실행 결과로 판정 표의 처리를 고른다. 표는 위에서부터 맞는 첫 행을 따른다.
7. 답 형태 확인: 열이 질문이 요구한 값과 맞는지, 건수는 COUNT 인지, 중복 행이 없는지(그레인과 DISTINCT), 최댓값과 최솟값에서 같은 값의 행이 더 있는지(동점), 통화별로 나뉘었는지 확인하고 `references/sql-output-format.md` 「직전 점검」 의 결과 점검을 한다. 어긋나면 SQL 을 고친다.
8. 대상 비정형 개수 확인: `unstructured_data_count`의 `target_table`에 대상 테이블 이름을, `query_condition`에 필터링 조건을 입력해서 연결된 비정형 문서들 개수를 파악한다.
9. 제출(반드시 마지막에 1회): 7단계까지 마쳤으면 `submit_sql` 을 부른다. 7단계까지 확인한 SQL 은 제출 전에 다시 점검하지 않는다(제출 오류는 아래대로 1회 고쳐 다시 낼 수 있다). 질문에 답하는 SQL은 `submit_sql` 의 `final_sql_query` 로 넣어 1회 제출한다. 사용자가 요청한 상위 N건 제한만 남긴다(「작성 규칙」의 행 수). 상세 행 목록이면 답변에 `total_rows_count` 로 전체 건수를 밝힌다. 시험 실행이 0행이어도 조건이 타당하면 제출한다. 제출 결과에 오류가 있으면 오류가 가리키는 곳을 고쳐 1회 더 제출하고, 그래도 실패하면 오류 문구로 답한다.

### 주의사항
- 3회 이상 `execute_sql`으로 조회를 해도 동일한 결과를 반환하면 `sql`을 크게 수정하거나, 해당 결과들 중 일부만을 반환한다.
   - 한 질문에 `execute_sql`을 5회 이상 호출을 할 이유가 대체로 없다.
- 구조형 질문(컬럼, 조인)은 해당 테이블 문서와 조인 문서만 읽고 답하며 SQL 도구를 부르지 않는다.
- 대상 비정형 개수 확인은 다른 skill들에 참고를 위한 정보를 제공한다.

## OKF 구성과 탐색

OKF 문서 안의 링크는 번들 루트 기준 절대경로(`/schemas/...`)로 적혀 있다. **읽을 때는 앞에 `okf` 를 붙여** 프로젝트 루트 기준 경로로 바꾼다 (예: `/schemas/APPADAMSUSER/tables/<TABLE>.md` → `okf/schemas/APPADAMSUSER/tables/<TABLE>.md`).
아래 경로는 프로젝트 루트 기준이며 읽기 도구에 그대로 넘긴다. 폴더 안의 파일은 늘거나 바뀔 수 있으므로, 특정 파일이 아니라 그 폴더의 index 로 들어가 찾는다.

| 경로 | 내용 | 쓰는 때 |
|---|---|---|
| `okf/domains/index.md` → 도메인 문서 | 업무 도메인 목록. 도메인 문서에 프로세스, 조회 기준, 「## 테이블 목록」(테이블 · 유형 (table_type) · 설명) | 데이터·비교 요청에서 가장 먼저. 후보 테이블 고르기(`sql-query` 「테이블 선택」) |
| `okf/schemas/index.md` → `okf/schemas/<OWNER>/index.md` → 테이블 문서(`tables/`, `views/`) | OWNER 목록, OWNER 별 테이블·뷰 목차(분류별 한 줄 설명), 테이블 문서(frontmatter `query_name`·`primary_key`·`tags`·`table_type`·`row_count`, `# Schema`, `# Joins`, `# T2S 힌트`, 그레인) | 목록 질문. 도메인 문서로 후보를 찾지 못한 표현. 테이블·컬럼 확정의 유일한 근거 |
| `okf/joins/index.md` → `okf/joins/<OWNER>/` 조인 문서 | 허브 테이블, 직접 조인 금지 쌍, 조인 1건 문서(`usable`, `cardinality`, `cartesian_risk`, `join_type_hint`, `fanout`) | 조인이 필요할 때. 다단계 경로는 테이블 문서 `# Joins` 절로 먼저 찾고, 전체 인접 목록(`okf/joins/graph.md`, 300줄 이상)은 그래도 못 찾을 때만 |
| `okf/codes/index.md` → 코드 문서 | 코드 컬럼의 DB 실측값 | 코드값 조건. 코드 문서가 없으면 테이블 문서의 코드/참조 열·`# T2S 힌트` 가 가리키는 코드 마스터를 조회한다 |
| `okf/glossary/index.md`, `okf/glossary/biz-rules/index.md` | 업무 용어 ↔ 컬럼 매핑, 업무 지식 글, 업무 매뉴얼 프로세스 규칙(도메인별 수십~수백 건) | 테이블을 고른 뒤, 약어·법인명 같은 값이 어느 컬럼인지 테이블 문서로 정해지지 않을 때. 프로세스 뜻이 필요하면 biz-rules index 에서 해당 도메인 문서 1~2개만. **테이블을 고르는 데는 쓰지 않는다** |
| `okf/t2s/index.md` → `okf/t2s/rules/`, `okf/t2s/examples/` | 질의 규칙 10종(선택 전용, 테이블 선택, 이름, 행 수, 날짜, soft-delete·유효기간, 큰 테이블, PII, 조인, 결과 해석)과 사람이 승인한 질문-SQL 예제 | 테이블 선택 때는 `okf/t2s/rules/table-selection.md` 를 반드시 읽는다. 다른 규칙은 `sql-query` 의 요지로 정해지지 않을 때만 index 로 골라 읽는다. 예제는 테이블·조건·조인의 참고 예시 |
| `okf/references/` | `tag-vocabulary.md`(frontmatter 태그 `size:`, `has:` 등의 뜻), `grain-samples.md`(테이블 1행 단위와 업무 키 실측), `code-value-samples.md`(코드값 샘플), `scenarios.md`(감사 시나리오 목록과 참조 테이블) | 태그 뜻이 헷갈릴 때, 중복 행·DISTINCT 판단, 코드값 샘플 |

- 탐색 순서: `okf/domains/index.md` 에서 업무에 맞는 도메인 문서 → 그 문서의 「## 테이블 목록」으로 테이블 선택(`sql-query` 「테이블 선택」 절) → 고른 테이블 문서 → 조인이 필요하면 테이블 문서의 `# Joins` 절에서 조인 문서. 도메인 문서로 후보를 찾지 못한 표현만 OWNER 목차를 보고, 목차로도 찾지 못할 때만 폴더 경로(`okf/schemas/<OWNER>/tables/`)로 파일 목록을 조회한다. 링크는 2단계까지만 따라간다.
- OKF 안에 없는 파일(목차에만 있고 문서가 없는 테이블, 없는 참고 문서)는 「번들에 없음」으로 두고 멈추지 않는다.
- 같은 단계에서 필요한 문서는 한 응답에서 함께 읽고, 같은 대화에서 이미 읽은 문서는 다시 읽지 않는다.

## 데이터베이스

| 항목 | 값 |
|---|---|
| DBMS | Oracle 19c (조회 계정 `AIAGT`, 운영 DB `ADTPRD`) |
| SQL 도구 | `execute_sql`(확인 실행), `submit_sql`(최종 제출) |
| 비정형 조회 도구 | `extract_target_key`, `fetch_unstructured_data`, `unstructured_data_count`|
| 접속 URL (`execute_sql` 의 `url`) | `oracle+oracledb://AIAGT:diag!agt00p@10.51.11.192:1527/?service_name=ADTPRD` (답변에 쓰지 않는다) |
| SQL 테이블명 | 테이블 문서 frontmatter 의 `query_name` (`APPADAMSUSER.<테이블>`, `SETADAMSUSER.<테이블>`) |
| 테이블·뷰 | OWNER 목차(`okf/schemas/<OWNER>/index.md`) 기준 |
| 조인 문서 | `okf/joins/` (직접 조인 금지 쌍은 `okf/joins/index.md`) |
| 번들과 DB 차이 | OKF 번들은 운영(PRD) 딕셔너리로 만들었다. 접속 DB 에 테이블·컬럼이 없거나(ORA-00942, ORA-00904) 행 수가 문서의 `row_count` 와 크게 다르거나 예상 밖 0건이 나오면 그 사실을 「확인 필요」에 적는다 |
| 날짜 | 대부분 `VARCHAR2` 문자열(`YYYYMMDD`, `YYYYMM`, `YYYYMMDDHH24MISS`). 기간 조건은 문자열 리터럴로 쓴다(`okf/t2s/index.md` 의 date-handling 규칙) |
| 코드값 | `okf/codes/index.md` 에서 코드 문서를 찾는다. 없으면 테이블 문서의 코드/참조 열·T2S 힌트가 가리키는 코드 마스터를 조회한다 |

## 테이블 선택

쓸 테이블은 문서만 보고 아래 순서로 고른다. 우선순위는 `okf/t2s/rules/table-selection.md` 를 읽고 따르며, 이 절은 그 규칙을 적용하는 방법이다. 고르는 일은 main agent 가 한다. subagent 는 넘겨받은 테이블이나 후보를 쓰고 이 절차로 다시 고르지 않는다.

1. 후보 모으기
   - 업무에 맞는 도메인 문서(`okf/domains/<도메인>.md`, 목록은 `okf/domains/index.md`)를 고른다. 두 업무에 걸치면 2개까지 본다.
   - 그 문서의 「## 테이블 목록」 표(`| 테이블 | 유형 (table_type) | 설명 (table_rule) |`)에서 아래를 모두 후보로 적는다. 하나만 고르지 않는다.
     - 설명이 질문의 대상·지표·조건과 맞는 테이블
     - 유형이 「종합리포트」·「리포트」인 테이블 전부. 여러 테이블을 합친 결합 테이블이라 설명이 출처 위주로 적혀 있어도 넣는다
   - 도메인 문서로 찾지 못한 표현이 있으면 그 표현만 OWNER 목차(`okf/schemas/<OWNER>/index.md`)에서 후보를 더한다.
    - 「시나리오」 유형과 테이블 문서 링크가 없는 테이블(예: 「(접근 범위 밖)」 표시)은 뺀다.
    - 비슷한 이름에서 추정한 테이블명(목록에 841만 있어도 840을 짐작하는 식)은 후보가 아니다. 후보는 도메인 문서 「## 테이블 목록」과 OWNER 목차에 실재하는 이름만 쓴다.
   - 도메인 문서의 「## 테이블과 조회 기준」 글 목록, 「## 관련 업무 지식」(`okf/glossary/index.md` 의 업무 지식 글), `okf/glossary/biz-rules/`(업무 매뉴얼 규칙)와 그 「관련 테이블」, 용어집은 후보를 모으는 데 쓰지 않는다. 업무 뜻이 헷갈릴 때만 `okf/glossary/index.md` 로 글 하나를 고르고, 프로세스 규칙이 필요하면 `okf/glossary/biz-rules/index.md` 에서 해당 도메인 문서 1~2개만 읽는다.
2. 순서 정하기: `table-selection.md` 의 유형 순서로 후보를 늘어놓는다. 유형은 표의 「유형 (table_type)」 칸(빈칸은 유형 없음)에서, OWNER 목차에서 더한 후보는 테이블 문서 frontmatter 의 `table_type` 에서 읽는다.
3. 고르기(앞 순서부터)
   - 앞선 후보부터 테이블 문서를 열어(한 응답에 2~3개씩), 필요한 개념(대상, 지표, 조건, 구분, 기간)마다 그것을 담는 컬럼이 `# Schema` 에 있는지 본다. 한글명이 질문 표현과 글자로 같지 않아도 같은 뜻이면 담는 것으로 본다.
   - 모든 개념을 담는 첫 후보를 쓴다.
   - 앞선 후보를 건너뛸 수 있는 이유는 「담지 못하는 개념이 있다」 하나다(`table-selection.md` 가 따로 정한 예외는 따른다). 아래는 건너뛸 이유가 아니다: 테이블이 질문보다 넓은 범위(다른 업무 단계)까지 담고 있다, 다음 후보가 더 딱 맞아 보인다, 다음 후보의 컬럼 한글명이 