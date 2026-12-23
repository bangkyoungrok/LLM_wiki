# 입력 유형 D (정형 DB × 비정형 인덱스/DB)

정형 쪽: DB.
비정형 쪽: 인덱스/DB (`fetch_unstructured_data` 가 매핑·키로 찾아 주는 인덱스에 등록된 문서).
**첨부 파일이 없음을 확인한 경우에만** 정할 수 있다(메인 skill 「입력 유형 D 하드 게이트」). 첨부 파일이 없으면 입력 유형 D 가 default 경로다.

## 절차

1. **정형 값 확보 + 매핑 JOIN.** 메인 skill 「1.1」에서 final_query(매핑 JOIN 포함) 확보 — `FILE_ID IS NOT NULL` 인 행이 비교 대상.
   1. **베이스 질의 작성.** `sql-query` 절차로 대상 테이블·조건을 정해 질의를 쓴다. SELECT 에는 ① 질문의 비교 값(금액, 일자, 거래처 등) ② 비정형 쪽과 대응할 식별 키(문서번호, 요청번호 등) ③ 매핑 키 컬럼(`TARGET_KEY1~3` 에 해당하는 컬럼)과 기준일자 컬럼(`TARGET_DT`)을 함께 넣는다.
   2. **매핑 식별.** 베이스 질의의 테이블 목록으로 `extract_target_key` 를 호출해 매핑 대상 테이블과 그 `TARGET_KEY1~3`·`TARGET_DT` 를 확인한다(아래 「매핑 식별」). 출력이 비어 있으면 매핑 대상이 없어 「조기 종료 답변」으로 간다(매핑 JOIN 도 붙이지 않는다).
   3. **매핑 JOIN.** 아래 「매핑 JOIN 검출」 골격으로 `AIPORTAL.AI_UNS_LECAY_FILES` 에 LEFT JOIN 해 비정형 문서 존재 여부를 검출한 SQL 을 `execute_sql` 으로 실행한다.
   4. **제출.** 매핑 JOIN 포함 SQL 을 `submit_sql` 으로 제출한다(1회). 매핑 JOIN 포함 SQL 을 한 번에 만들어 제출하고, 베이스 질의만 제출하고 나중에 JOIN 을 붙이는 재작성은 하지 않는다.
2. **개수 확인.** `unstructured_data_count(target_table, query_condition)` 로 비정형 데이터 개수 확인 — 0건이면 「조기 종료 답변」(`references/answer-format.md`). 메인 skill 「2.1.1」 기준: `extract_target_key` 로 확정한 매핑 대상 테이블의 `TARGET_TABLE`과, 베이스 질의의 WHERE 조건(필터)을 `query_condition`으로 넣는다.
3. **decompose_query 구성.** 매핑 JOIN 이 매칭한 행(`FILE_ID IS NOT NULL`)의 `grid_data` 키 값과, `extract_target_key` 결과가 주는 `TARGET_KEY1~3`(컬럼명)으로 만든다(메인 skill 「decompose_query 구성 규칙」 1·2·7 포함).
4. **비정형 값 확보.** `fetch_unstructured_data` →(0건) 재호출(메인 skill 「0건일 때 재호출」).
5. **테이블 구조 참조.** 메인 skill 「2.2」로 `extract_target_key` 출력이 있는 매핑 대상 테이블의 `# Schema` 를 확인해 비교할 컬럼의 의미를 정한다.
6. **비교·검증·답변.** 메인 skill 의 「비교 규칙」과 「심화 검증」을 적용하고, `references/answer-format.md` 「답변 형식」으로 답한다.

**조기 종료:** grid_data 0행, 매핑 대상 없음, 문서 0건이면 「조기 종료 답변」으로 종료한다.

## 매핑 식별 (`extract_target_key`)

베이스 질의의 실제 테이블명 리스트(서브쿼리·CTE 포함, alias 아닌 실명)를 받아, 그중 매핑 대상인 테이블의 `TARGET_KEY1~3`·`TARGET_DT` 를 반환한다. **출력에 없는 테이블은 매핑 대상이 아니다.** **제출 전** 베이스 질의 테이블로 호출해 매핑 JOIN 의 키 컬럼을 정한다.

입력 예시

```json
{
  "table_list": ["TI_BQMS840", "TI_GRPF841", "TI_GMCS011"]
}
```

출력 예시 (TI_GMCS011 은 매핑 테이블에 없어 빠짐)

```json
[
  {"TARGET_TABLE": "TI_BQMS840", "TARGET_KEY1": "SITE_CD", "TARGET_KEY2": "REQ_NO", "TARGET_KEY3": "REQ_SEQ"},
  {"TARGET_TABLE": "TI_GRPF841", "TARGET_KEY1": "SMSG_STAT_NO", "TARGET_KEY2": "STAT_NO", "TARGET_KEY3": null},
  ...
]
```

## 매핑 JOIN 검출

`AIPORTAL.AI_UNS_LECAY_FILES` 은 첨부파일 등록 정보 + 매핑이다. `TARGET_KEY1~3` 은 대상 정형 테이블의 **키 컬럼명**, `KEY1~3` 은 해당 첨부파일 행의 **실제 키 값**이다. 정형 행이 첨부파일과 연결되면 `KEYn` 이 그 행의 `TARGET_KEYn` 컬럼 값과 일치한다.

베이스 질의 결과를 `t` 로 받아 LEFT JOIN 한다. 매핑 대상 테이블이 n 개면 JOIN 을 n 개 붙인다.

```sql
SELECT t.*, m1.SYSTEM AS SYS_1, m1.SUB_SYSTEM, m1.FILE_ID, m1.FILE_YN, m1.FILE_NM
FROM ( <베이스 질의> ) t
LEFT JOIN AIPORTAL.AI_UNS_LECAY_FILES m1
  ON m1.TARGET_TABLE = '<대상 테이블, 예: TI_BQMS840>'
 AND m1.KEY1 = t.<TARGET_KEY1 컬럼, 예: SITE_CD>
 AND m1.KEY2 = t.<TARGET_KEY2 컬럼, 예: REQ_NO>
 AND (m1.KEY3 = t.<TARGET_KEY3 컬럼> OR m1.KEY3 IN ('', 'N'))
 AND m1.INDEXING_RESULT = 'S'
```

- `m1.INDEXING_RESULT = 'S'` 를 JOIN 조건에 넣는다. `S` 는 인덱싱 성공이고, `NULL`·다른 값은 인덱싱 미완료·실패이므로 비교 대상에서 제외된다.
- `m1.FILE_ID IS NOT NULL` → 비정형 문서 연결 행(비교 대상). `IS NULL` → 문서 없음.
- **다중 조건행 중 비교 대상 1행(또는 해당 행 묶음) 선별.** 한 식별 키(TCMS_NO 등)에 조건 행이 여러 개면(분기·부문·항목별 행), 그중 문서에 연결된 행(`FILE_ID IS NOT NULL`)을 비교 대상으로 쓴다. 연결된 행이 여러 개면 문서와 같은 기간·제품군·인센티브 종류 범위의 행으로 좁혀 비교하고, 선택 기준을 「가정」에 쓴다. 연결된 행이 하나도 없는데 조회 결과가 여러 행이면, 그중 문서 내용(기간·제품·요율)과 가장 일치하는 행을 비교 대상으로 고르지 않고 「확인 필요」에 "문서 연결 행 없음, N행 중 대조 행 특정 불가"를 적고 비교를 진행하지 않는다. 질문·문서에 없는 조건(연도, 채널, 제품 약어)을 WHERE 에 추가해 조회 범위를 좁히지 않는다 — 대상 식별 키만 조건으로 쓰고, 행 선별은 연결·문서 기준으로 한다.
- `TARGET_KEY3` 이 null·빈 값이면(`''`·`N`) 그 조인을 생략한다.
- 매핑 대상이 2개 이상이면 대상마다 `m1`, `m2`… LEFT JOIN 을 붙여 각각의 문서 메타를 확보한다.
- `FILE_YN`(파일 존재 Y/N), `FILE_PATH`, `SYSTEM` 은 문서 특정 근거로 쓰며, 답변에 그대로 노출하지 않는다.

## 유효성 판정 보강

- 매핑 JOIN: final_query 에 `AIPORTAL.AI_UNS_LECAY_FILES` LEFT JOIN 이 대상 테이블·키 컬럼·`INDEXING_RESULT = 'S'` 조건으로 붙어 있는지, 비교 대상이 `FILE_ID IS NOT NULL` 행으로 선별됐는지.
- 매핑 대상: `extract_target_key` 결과·JOIN 이 final_query 의 실제 테이블과 일치.
- 문서 ↔ 정형 대응: `query_condition` 이 decompose_query 에 없는 문서는 비교에서 제외.

## 호출 횟수 (한 턴 완주)

`sql-query` 절차 + `extract_target_key` 1회 + 매핑 JOIN(`execute_sql` 1회) + `submit_sql` 1회 + `unstructured_data_count` 1회 + `fetch_unstructured_data` 1회.

**이어하기:** `extract_target_key` 1회 + `fetch_unstructured_data` 1회. 정형 조회·JOIN 재실행 금지, 이전 턴의 final_query 와 조회 결과 사용.

## 예시 (첨부 파일 없는 세션)

질문: "견적 요청 QT25102793 의 예산이 연결 문서와 맞아?" (세션에 첨부 파일 없음)

1. **입력 유형 결정 (게이트 확인)**: `sandbox_list_files`·`kb_read_pages` 로 첨부 파일이 없음을 확인 → 정형 쪽 = DB, 비정형 쪽 = 인덱스/DB → **입력 유형 D**.
2. 베이스 질의 → `SELECT SITE_CD, REQ_NO, REQ_SEQ, CAMPAIGN_NM, BUDGET_AMT, CURR FROM APPADAMSUSER.TI_BQMS840 WHERE REQ_NO = 'QT25102793' ORDER BY REQ_NO` (키 컬럼 포함)
3. `extract_target_key` → 입력 `["TI_BQMS840"]` → TI_BQMS840 의 키는 SITE_CD, REQ_NO, REQ_SEQ
4. **매핑 JOIN** → `LEFT JOIN AIPORTAL.AI_UNS_LECAY_FILES m ON m.TARGET_TABLE='TI_BQMS840' AND m.KEY1=t.SITE_CD AND m.KEY2=t.REQ_NO AND (m.KEY3=t.REQ_SEQ OR m.KEY3 IN ('','N')) AND m.INDEXING_RESULT='S'` → 이 JOIN 포함 SQL 을 `execute_sql` 으로 실행해 연결 문서 존재 확인
5. `submit_sql` (매핑 JOIN 포함 SQL) → 결과: `FILE_ID IS NOT NULL` 인 행 1건(비교 대상). 조건절에 REQ_NO 만 확정돼 decompose_query: `[{"TARGET_TABLE": "TI_BQMS840", "KEY2": "QT25102793", "QUERY_CONDITION": "{\"REQ_NO\": \"QT25102793\"}"}]`
6. `unstructured_data_count` → 2건 (>0) → 진행
7. `# Schema` 참조 → `okf/schemas/APPADAMSUSER/tables/TI_BQMS840.md` 의 `# Schema` 에서 `BUDGET_AMT` = 계획예산, `CURR` = 통화임을 확인(문서의 "Planned Budget" ↔ `BUDGET_AMT` 대응)
8. `fetch_unstructured_data` → 문서 2건 → 비교: 견적서 문서의 Planned Budget 350000 과 일치. 다른 문서(pdf)는 예산 값 없어 견적서 문서 기준으로 판정
9. 답변 → `references/answer-format.md` 「답변 형식」 리포트: "QT25102793 의 예산 350,000 EUR 은 연결된 견적서 문서의 계획 예산과 일치합니다. (1건 중 1건 일치)"