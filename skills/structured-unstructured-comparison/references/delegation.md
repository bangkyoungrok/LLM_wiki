# sub-agent 위임

sub-agent 는 이 대화를 보지 못하므로 prompt 에 필요한 것을 모두 넣는다. 돌려받은 결과는 그대로 쓰고, 같은 문서를 다시 읽지 않는다. 세 sub-agent 가 있다. `term-grounding`(정형 조회, **그라운딩** 단계), `index-matcher`(입력 유형 B 대량 행, **매칭 확인** 단계), `compare-worker`(**판정** 단계).

## term-grounding — 정형 조회 그라운딩

맡기는 때: `references/sql-query.md` 「테이블 선택」의 후보 확인이 어려울 때(후보 테이블 3개 이상, 또는 확인할 코드값 2개 이상). 테이블을 고르는 일은 main agent 가 하고, 넘긴 후보 테이블마다 표현을 컬럼·코드값·조인에 연결해 확인하는 것만 맡긴다.

위임 prompt:

```text
목적: <사용자 질문 원문 또는 비교 요지>
테이블: <query_name, 테이블 문서 경로>  (후보 전체, table-selection 순서대로)
알고 싶은 것: <확인할 업무 표현·컬럼·코드값, 없으면 「테이블 전체 요약」>
분석 기간: <큰 테이블 값 확인에 쓸 기간>
```

돌려받는 것: 테이블 정보 카드(테이블별 요약, 표현→컬럼, 코드값 뜻, 연결, 주의할 것, 모호·미확인, 실행한 SQL). 카드로 main agent 가 테이블·컬럼을 직접 고르고, 카드의 「근거 문서」와 맞지 않는 곳만 직접 확인한다.

`term-grounding` 은 `agent_studio_project_view`·`execute_sql` 만 쓴다(응답 12회, 테이블 문서 10개, `execute_sql` 6회). 테이블 고르기·답변용 SQL 작성·`submit_sql`·다른 agent 위임은 하지 않는다.

## index-matcher — 입력 유형 B 대량 행 매칭 확인

맡기는 때: 입력 유형 B(정형 쪽 첨부 스프레드시트 × 비정형 인덱스)에서 데이터 행이 많아 한 응답에서 전체 행의 키 값을 읽고 `peek_unstructured_data` 로 매칭 여부를 모두 확인하기 어려울 때(메인 skill 「대량의 비교 행」 기준, 예: 데이터 행 300행 초과). 목적은 **비정형 인덱스에 매칭되는 행을 골라내는 것**(필터링)이지 판정이 아니다. 300행 미만은 main agent 가 직접 한다.

행 묶음: main agent 가 스프레드시트 데이터 행을 200행짜리 묶음으로 나눈다(마지막 묶음은 200행 미만 가능). 묶음마다 독립적이라 한 응답에 여러 `project_sub_task` 를 묶어 동시 위임할 수 있다(메인 skill 「⚠️ 핵심 규칙」 tool 예외). 상세 위임 규칙은 `references/type_B.md` 「입력 유형 B 대량 행」.

위임 prompt:

```text
session_id: <사용자 메시지의 원 세션 id를 그대로>
file_name: <첨부 스프레드시트 파일명>
sheet: <분석 대상 시트명(또는 "첫 시트")>
range: <행 묶음 범위 [start, end), 0-based 데이터 행(헤더 제외)>
TARGET_TABLE: <extract_target_table 에서 고른 대상 테이블명>
TARGET_KEY1~3: <그 행의 키 컬럼명>
key_columns: <스프레드시트 열명↔키 컬럼 대응>
chunk_id: <묶음 식별자>
```

돌려받는 것: 묶음마다 매칭 건수, 매칭된 키 값(행 수·문서 건수), 대표 문서(`title`·`SYSTEM`), 매칭 안 된 키 값, 확인 불가 범위. main agent 는 모든 묶음의 **매칭된 키 값**을 합쳐 최종 `decompose_query` 를 구성하고 `fetch_unstructured_data` 1회(0건이면 재호출 1회)로 연결 문서를 가져온다. 매칭된 키 값이 없으면 「조기 종료 답변」으로 간다.

`index-matcher` 는 샌드박스(`session_id`)와 `peek_unstructured_data`(존재·매칭 확인용)만 쓴다. 원문 조회(`fetch_unstructured_data`), SQL 도구, 판정(값 대조)을 하지 않으며, 다른 agent 에게 일을 맡기지 않는다.

## compare-worker — 판정 위임

위임 판단: 연결된 문서가 3건 초과이거나, 비교할 행 × 항목이 많아 한 응답에서 판정이 어려워지면(메인 skill 「대량의 비교 행」 기준, 예: 100행 초과) `project_sub_task` 로 `compare-worker` 에 행별·문서별 값 추출과 판정을 맡긴다. 행 수가 많아도 정형 조회(final_query)는 1회만 실행하고, `compare-worker` 에 행 묶음으로 나눠 넘긴다(정형 조회 재조회 금지). 문서 2건 이하의 단순 대조는 main agent 가 직접 한다.

연결 문서 원문(`content`) 넘기기: 원문을 위임 prompt 로 전부 넘길 수 있으면 넘긴다. 대량의 행에서 원문이 prompt 용량(8192 token 이하 반환, prompt 도 과장 금지)에 맞지 않으면 **원문 대신 묶음의 `decompose_query` 원소**를 넘긴다. 이 경우 `compare-worker` 가 자기 묶음 원소로 `fetch_unstructured_data` 를 2회까지(초기 1회 + 0건 재호출 1회) 호출해 원문을 확보한 뒤 판정한다. main 의 최종 `fetch_unstructured_data`(1회)와 횟수·역할이 다르다 — main 은 비교 대상 문서를 확보하고, `compare-worker` 는 자기 묶음 원문을 못 넘긴 경우에만 확보한다.

위임 prompt:

```text
질문: <원 질문. 비교 포인트(없으면 "미지정"). 질문이 비교 항목들을 열거하면 그 아이템 목록을 빠짐없이 그대로 포함하고, "각 항목별 전부 1:1 판정, 요약 축소 금지" 명시>
입력 유형: <A / B / C / D>
정형 행: <행마다 키 값 + 비교 대상 컬럼 값. 첨부 파일이면 파일명 + 시트 + 행 위치와 함께>
연결 문서: <문서마다 content + title + _id_group + SYSTEM. 첨부 문서(입력 유형 A·C)면 파일명 + 페이지/위치 + sand-box 로 뽑은 값. 원문을 넘기지 못하는 대량 행이면 「없음(아래 decompose_query 참조)」>
decompose_query: <원문을 넘기지 못할 때만 — 이 묶음의 원소(TARGET_TABLE + KEYn + QUERY_CONDITION)만>
# Schema 행: <비교 대상 컬럼마다 컬럼명 + 한글명 + 코드/참조 + 비고 (입력 유형 C·D 만)>
심화 검증: <적용할 점검 항목. 없으면 「전 항목」>
```

입력 유형 C·D(정형 쪽 DB)면 비교 대상 컬럼별로 `# Schema` 행(메인 skill 「2.2」 참조 결과)을 반드시 넣는다. compare-worker 는 SQL 도구를 쓰지 못하므로 컬럼의 업무 의미는 이 행으로만 알 수 있다.

돌려받는 것: 항목별 판정표, 심화 검증 결과, 비교 불가 항목·사유, 인용 근거(자기 `fetch_unstructured_data` 로 확보한 문서면 그 사실 포함). `references/answer-format.md` 4.1~4.5 섹션에 대조해 리포트에 쓴다. 판정의 최종 책임과 리포트 조립은 main agent 가 한다.

## 공통

- 실패 재위임: sub-agent 가 결과 없이 실패하거나 실질 내용 없이 반환하면 main agent 가 같은 위임 prompt 로 1회만 재위임한다. 묶음 위임은 실패한 묶음만. 재위임도 실패하면 "확인 불가(사유)"로 기록하고 진행하며, sub-agent 내부의 도구 재시도와는 별개다(메인 skill 「Sub-agent 실패 재위임」).
- 다시 묻기: 모호한 비교 포인트나 대응이 안 되는 문서, `index-matcher` 가 "확인 불가"로 돌려준 범위에 대해 사용자에게 다시 묻는 일은 main agent 가 하며, 답변에서 묻는다(`references/answer-format.md` 「다시 묻기」).
- 최종 제출: `submit_sql` 호출, 최종 답변은 main agent 가 한다. `fetch_unstructured_data` 는 main agent 가 최종 1회(「3.」)로 비교 대상 문서를 확보하고, `compare-worker` 는 원문을 prompt 로 넘기지 못한 대량 행의 묶음에 한해 2회까지(초기 1회 + 0건 재호출 1회) 호출한다. `compare-worker` 는 SQL 도구를 쓰지 않는다. `index-matcher` 는 샌드박스 + `peek_unstructured_data`(존재·매칭 확인용)만 쓴다.
- sub-agent 는 다른 agent 에게 일을 재위임하지 않는다.