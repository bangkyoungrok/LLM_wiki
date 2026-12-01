# 입력 유형 C (정형 DB × 비정형 파일)

정형 쪽: DB. 비정형 쪽: 사용자가 첨부한 문서·이미지(문서 성격으로 판정된 스프레드시트 포함).
비정형 쪽이 첨부 문서이므로 매핑 테이블·색인과 **무관**하다 — `extract_target_key`·매핑 JOIN·`unstructured_data_count`·`fetch_unstructured_data` 를 **호출하지 않는다**.

## 절차

1. **베이스 질의 작성.** 메인 skill 「1.1」의 **베이스 질의**를 만든다. **매핑 JOIN·`extract_target_key` 없음**(비정형이 첨부 문서라 색인과 무관). SELECT 에는 질문의 비교 값(금액, 일자, 거래처 등)과 비정형 쪽과 대응할 식별 키(문서번호, 요청번호 등)만 넣으면 된다(매핑 키 컬럼 불필요). 제출은 2(문서 키 값으로 테이블 검증) 이후에 한다.
2. **문서 키 값으로 테이블 검증.** 첨부 문서의 식별 값(문서번호·요청번호·전표번호 등)은 고른 테이블이 맞는지 판정하는 가장 확실한 근거다. 제출 전에 `references/sql-query` 「값 확인」의 여러 후보 테이블 SQL(`UNION ALL` + `EXISTS`)로 그 값이 후보 테이블 각각에 있는지를 `execute_sql` 1회로 확인한다. 값이 고른 테이블에 없고 다른 후보에만 있으면 그 테이블로 바꾸고 메인 skill 「1.1」의 「테이블 선택」 기록 줄에 적는다.
3. **제출.** 검증된 베이스 질의를 final_query 로 `submit_sql` 1회 제출한다.
4. **키 값 대응.** DB 행(`grid_data`) ↔ 첨부 문서는 **키 값으로 대응**한다(grid_data 의 식별 키 = 문서의 식별 값. 대응 기준은 인용 근거와 「가정」에).
5. **비정형 값 확보.** 첨부 문서 값: `kb_read_pages` →(실패·불안정) `sand-box`.
6. **테이블 구조 참조.** 메인 skill 「2.2」로 베이스 질의에 쓰인(비교 값·식별 키가 있는) 테이블의 `# Schema` 를 확인해 비교할 컬럼의 의미를 정한다.
7. **비교·검증·답변.** 메인 skill 의 「비교 규칙」과 「심화 검증」을 적용하고, `references/answer-format.md` 「답변 형식」으로 답한다.

**조기 종료:** grid_data 0행, 또는 첨부 문서에서 값 추출 불가·대응 문서 없으면 「조기 종료 답변」(`references/answer-format.md`)으로 종료한다. 단 2(문서 키 값으로 테이블 검증)를 아직 안 했으면 종료 전에 문서 식별 값을 후보 테이블에 1회 확인하고, 다른 테이블에 있으면 그 테이블로 바꿔 1회 재조회한 뒤에도 0행이면 종료한다.

## 유효성 판정 보강

- 매핑 JOIN: final_query 에 `AIPORTAL.AI_UNS_LECAY_FILES` LEFT JOIN 이 **없는지** 확인.
- 문서 ↔ 정형 대응: 키 값 대응 기준에 맞지 않는 행·문서는 「비교 불가(대응 없음)」으로 제외.
- 한 문서에 행이 여러 개 대응하면 그 행들을 함께 보고 판단한다.

## 호출 횟수 (한 턴 완주)

`sql-query` 절차(베이스 질의, 매핑 JOIN 없음) + `execute_sql` 1회(2의 문서 키 값 테이블 검증) + `submit_sql` 1회 + `kb_read_pages`(첨부 문서 값, → 실패 시 `sand-box`). `extract_target_key`·매핑 JOIN·`unstructured_data_count`·`fetch_unstructured_data` 없음.

**이어하기:** `kb_read_pages`(첨부 문서)로만 값을 읽고, `extract_target_key`·`fetch_unstructured_data` 는 호출하지 않는다. 이전 턴의 final_query 와 조회 결과를 쓴다.