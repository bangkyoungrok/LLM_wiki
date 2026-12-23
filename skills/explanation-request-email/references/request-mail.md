# 첫 소명 요청 메일 (request)

`skills/explanation-request-email/SKILL.md` 2단계에서 `mode` 가 `request` 일 때 읽는 문서다. 이상탐지 데이터의 행에 대해 처음으로 소명을 요청하는 메일의 재료, 하는 일, 구성, 예시를 둔다. 첨부 엑셀은 포탈이 만들어 붙이므로 엑셀을 만들지 않는다. 고정 문구, 유형별 문장 틀, 용어, 출력 형식, 쓰는 법은 `skills/explanation-request-email/SKILL.md` 를 따른다.

## 1. 재료

| 메일에 쓰는 값 | 가져오는 곳 |
|---|---|
| 대상 | 이상탐지 데이터의 행이 공통으로 가진 법인 표기 (SKILL.md 「1. 입력」) |
| 점검대상 | 보고서 「1. 점검 시나리오」, 「점검 조건」에서 이상이 발견된 업무·항목을 짧게 (예: 마케팅비 지급요청) |
| 이상유형 | 고른 유형에 맞는 이름을 짧게 (예: 월별 집계 이상, 과지급) |
| 대상기간 | 이상탐지 데이터에 기간·일자 열이 있으면 그 범위. 없으면 보고서 「조회된 결과」 표의 「분석 기간」 |
| 건수 | 이상탐지 데이터의 행 수 |
| 금액 합계 | 이상탐지 데이터의 금액 열 합계. 통화 열이 있으면 통화별로 |
| 정상기준 | 보고서 「점검 조건」을 「원래 이래야 한다」는 문장으로 바꾼 것 |
| 확인사실 | 이상탐지 데이터에서 기준과 비교한 열과 그 차이 |

**쓰지 않는 재료**: 보고서 전체 기준의 건수·금액, 「2. 점검 목적」의 잡으려는 행위와 의도, 4절 「두드러진 사례」, 5절 테이블 표, 부록, 「※ 참고」.

## 2. 하는 일

1. **유형 고르기**: 점검 조건을 보고 SKILL.md 4장의 A~E 가운데 하나를 고른다. 수량이나 금액이 기준(상한)을 넘으면 A, 계약 조건보다 많이 준 것은 B, 계약에 없는 지급은 C, 같은 건을 두 번 처리한 것은 D, 결재가 빠진 것은 E 다.
2. **열 뜻 알기**: 메일에서 가리킬 열(기준값, 실제값, 차이, 금액, 식별키)의 뜻을 아래 순서로 정한다. 앞에서 정해지면 뒤는 보지 않는다.
   1. 열 이름이 한글명이면 그 이름과 시나리오 설명.
   2. 시나리오 SQL(「시나리오 JSON」의 `scenario_sql`)에서 그 열을 만드는 식. 예: `COUNT(DISTINCT YM) AS HIT_YM_CNT` 는 신호가 나온 월 수, `SUM(<금액>)` 은 금액 합계.
   3. OKF 문서: 시나리오 SQL 이 읽는 테이블의 `okf/schemas/<OWNER>/tables/<테이블>.md` 에서 `# Schema` 표의 컬럼명·한글명·코멘트. 코드 열은 `okf/codes/`, 약어는 `okf/glossary/index.md`. 필요한 문서만 한 응답에서 함께 읽는다.
   4. 추정: 위에서 정해지지 않으면 열 이름, 값의 모양, 시나리오 설명으로 추정하고 「확인 필요」에 적는다.
3. **규모 세기**: 건수는 행 수다. 금액 합계는 금액 열 값을 앞에서부터 한 번, 뒤에서부터 한 번 더해 두 값이 같을 때 쓴다. 다르면 `{확인 필요: 금액 합계}` 로 둔다.
4. **건별 요약**: 행이 5개 이하면 건마다 식별키와 확인사실·금액을 쓴다. 6개 이상이면 첨부된 엑셀 파일로 넘긴다.

## 3. 구성

위에서 아래 순서다. 각 구성 요소 사이에는 빈 줄을 하나 둔다. 첨부 엑셀은 파일 이름 대신 「첨부된 엑셀 파일」로 가리킨다.

| 순서 | 구성 | 필수/조건부 | 쓰는 법 |
|---:|---|:---:|---|
| 1 | 인사 | 필수 | SKILL.md 「3.3」 |
| 2 | 서두 | 필수 | SKILL.md 「3.3」 |
| 3 | `1. 확인된 이상징후` | 필수 | `- 대상: <대상기간>, <건수>건, <금액 합계>` / `- 기준: <정상기준>` / `- 확인 내용: <확인사실>`. 확인 내용은 「기준 → 확인된 사실 → 차이」 순서로, 비교한 열을 그 뜻으로 가리킨다 |
| 3-1 | 건별 요약 | 조건부 (5행 이하) | `- <식별키>` 아래 `1) <확인사실> (<금액>)` |
| 4 | `2. 회신 방법` | 필수 | SKILL.md 「3.1」 |
| 5 | `3. 회신 기한` | 필수 | SKILL.md 「3.4」 |
| 6 | 첨부파일 유의사항 | 필수 | SKILL.md 「3.2」 한글 |
| 7 | 맺음 | 필수 | SKILL.md 「3.3」 |
| 8 | 구분선과 `[English]` | 필수 | SKILL.md 「3.3」 |
| 9 | 영문 본문 | 필수 | 1~7 을 같은 순서로 영어로. `1. Anomaly identified` (`- Scope:`, `- Standard:`, `- Finding:`), `2. How to reply`, `3. Reply due:`, SKILL.md 「3.2」 영문, 맺음 |

## 4. 비교 결과 행일 때

이상탐지 데이터가 비교 결과 행(SKILL.md 「1. 입력」)이면 1~3장에서 아래만 바꾼다. 회신 방법, 회신 기한, 첨부파일 유의사항, 맺음, 영문 본문은 같다.

| 1~3장 항목 | 비교 결과 행일 때 |
|---|---|
| 유형 | F. DB·파일 값 불일치 |
| 대상 | 행이 공통으로 가진 법인 표기. 없으면 찾지 않고 제목·서두에서 뺀다 |
| 점검대상 | 항목과 사유가 가리키는 업무를 짧게 (예: 지급 요율) |
| 이상유형 | `DB·파일 값 불일치` / `DB/File Value Mismatch` |
| 열 뜻 알기 | 항목 이름(예: `PAY_RATE`)은 그대로 쓴다. 뜻을 모르면 필요할 때만 OKF 문서에서 그 컬럼의 한글명·설명을 찾아 괄호로 덧붙인다. 찾지 못하면 이름만 쓴다 |
| 대상 행 | 판정이 「차이 있음」인 행만. 「일치」 등 다른 판정의 행은 쓰지 않는다 |
| 규모 | 「차이 있음」 항목 수. 금액 열이 없으면 금액은 쓰지 않는다 |
| `1. 확인된 이상징후` | `- 대상: <n>개 항목` / `- 기준: DB에 등록된 값과 파일(문서)에 적힌 값은 같아야 함` / `- 확인 내용: 아래 항목에서 DB값과 파일 값이 서로 다른 것으로 보입니다.` 다음에 항목마다 `- <항목>(<뜻>)` 아래 `1) DB값: <값> / 파일 값: <값>` / `2) 사유: <설명>` |

- 사유는 사유 열을 참고하되, 두 값을 보고 무엇이 어떻게 다른지 데이터로 말한다. 사유 열을 그대로 옮기지 않고 받는 사람이 알 수 있는 문장으로 쓴다.
- 항목이 6개 이상이면 항목별 나열은 5개까지 쓰고 `외 <n>개 항목은 첨부된 엑셀 파일 참고` 를 붙인다.

## 5. 예시

### 5.1 SQL 결과 행

컬럼 물리명과 데이터는 실제 실행 입력(C5B3 SEPCO)에서 가져왔다. **내용(EO 수, 송장 기간)은 이 시나리오에만 해당한다. 다른 시나리오에서는 구성과 문구만 따른다.**

입력: `anomaly_data` 2행(모두 C5B3 SEPCO, 금액 열 `HIT_AMT` 합계 KRW 11,053,735,099). 보고서 조회 결과(42개 벤더, 약 278.2억 원)는 쓰지 않는다.

````markdown
# 메일 초안

## 제목
[C5B3 (SEPCO)] 마케팅비 지급요청 월별 집계 이상 소명 요청 / Request for Clarification: Marketing Expense Payment Request Monthly Aggregation Anomaly

## 본문
안녕하십니까. 경영진단팀입니다.

C5B3 (SEPCO)의 마케팅비 지급요청에 대해 아래와 같은 이상징후가 확인되어 상세 내용 확인 및 소명을 요청드립니다. 상세 내용은 첨부된 엑셀 파일을 참고하시고, 본 메일 발송일로부터 7일 이내 17시(현지시간)까지 회신 부탁드립니다.

1. 확인된 이상징후
   - 대상: '25. 11∼'26. 10월, 2건, KRW 11,053,735,099
   - 기준: 벤더별 월 지급요청은 송장 기간이 집계 월과 맞아야 하고, EO 수가 지급요청 수를 넘는 달이 반복되지 않아야 함
   - 확인 내용: 첨부된 엑셀 파일의 2개 벤더 모두 송장 기간이 집계 월과 겹치지 않는 달에 EO 수가 지급요청 수보다 많은 경우가 8∼9개월 반복된 것으로 보입니다.
   - ABENSONVENTURESINC (0002117021)
     1) 8개월 반복, 상세 지급요청 286건 (KRW 6,821,245,122)
   - STARAPPLIANCECENTER,INC. (0002117029)
     1) 9개월 반복, 상세 지급요청 134건 (KRW 4,232,489,977)

2. 회신 방법
   - 엑셀 파일의 행마다 아래 3가지 기재 후, 엑셀과 증빙 파일을 회신 메일에 첨부
   - 문제여부: '문제있음' 또는 '문제없음' 중 하나
   - 소명 내용: 해당 건에 대한 설명
   - 증빙 파일1, 2, …: 첨부한 증빙 파일의 이름(확장자 포함), 행마다 1개 이상
     · 칸이 부족하면 '증빙 파일3'처럼 열 추가
     · 한 파일이 여러 행의 증빙이면 같은 파일 이름 반복 기재 가능

3. 회신 기한: 본 메일 발송일로부터 7일 이내 17시(현지시간)

※ 첨부파일 유의사항
   - 압축 파일, 비밀번호 설정 파일 첨부 불가
   - 사진은 메일 본문·엑셀에 붙여넣지 말고 파일로 첨부
   - 엑셀·PPT 안에 파일·링크 삽입 불가

기타 문의사항이 있으시면 별도 문의하여 주시기 바랍니다.

감사합니다.

--------------------------------------------------

[English]

Hello. This is the Management Advisory Team.

The following anomaly was identified in marketing expense payment requests at C5B3 (SEPCO). We request that you review the details and provide an explanation. Please refer to the attached Excel file and reply within 7 days of the date this email was sent, by 17:00 (local time).

1. Anomaly identified
   - Scope: Nov 2025 – Oct 2026, 2 cases, KRW 11,053,735,099
   - Standard: For each vendor, the invoice period of monthly payment requests should match the aggregation month, and months in which the EO count exceeds the payment request count should not repeat.
   - Finding: For both vendors in the attached Excel file, the EO count appears to exceed the payment request count repeatedly for 8–9 months in which the invoice period does not overlap the aggregation month.
   - ABENSONVENTURESINC (0002117021)
     1) Repeated for 8 months, 286 detailed payment requests (KRW 6,821,245,122)
   - STARAPPLIANCECENTER,INC. (0002117029)
     1) Repeated for 9 months, 134 detailed payment requests (KRW 4,232,489,977)

2. How to reply
   - Fill in the 3 items below for each row of the Excel file, then attach the Excel file and supporting files to your reply
   - 문제여부 (Issue): either '문제있음' (issue) or '문제없음' (no issue)
   - 소명 내용 (Explanation): explanation for the case
   - 증빙 파일1, 2, … (Supporting files): name of each attached supporting file (with extension), at least one per row
     · If more cells are needed, add columns such as '증빙 파일3'
     · If one file supports several rows, the same file name may be repeated

3. Reply due: Within 7 days of the date this email was sent, by 17:00 (local time)

※ Attachments
   - No compressed or password-protected files
   - Attach photos as files; do not paste them into the email body or Excel
   - No embedded files or links in Excel or PowerPoint files

Please contact us separately if you have any questions.

Thank you.

## 확인 필요
- 없음
````

### 5.2 비교 결과 행

데이터는 가상이다. 입력: `anomaly_data` 1행(검사항목 `PAY_RATE`, DB값 `ITEM:0.2%, 0.85%`, 파일 값 `C7: 1.85%`, 판정 차이 있음, 사유 「DB Mobile, Computer 요율과 문서 요율 불일치」). `scenario_md` 없음. 법인 열 없음.

````markdown
# 메일 초안

## 제목
지급 요율 DB·파일 값 불일치 소명 요청 / Request for Clarification: Payment Rate DB/File Value Mismatch

## 본문
안녕하십니까. 경영진단팀입니다.

지급 요율에 대해 아래와 같은 이상징후가 확인되어 상세 내용 확인 및 소명을 요청드립니다. 상세 내용은 첨부된 엑셀 파일을 참고하시고, 본 메일 발송일로부터 7일 이내 17시(현지시간)까지 회신 부탁드립니다.

1. 확인된 이상징후
   - 대상: 1개 항목
   - 기준: DB에 등록된 값과 파일(문서)에 적힌 값은 같아야 함
   - 확인 내용: 아래 항목에서 DB값과 파일 값이 서로 다른 것으로 보입니다.
   - PAY_RATE(지급 요율)
     1) DB값: ITEM:0.2%, 0.85% / 파일 값: C7: 1.85%
     2) 사유: DB에 등록된 Mobile, Computer 요율(0.2%, 0.85%)이 문서에 적힌 요율(1.85%)과 다름

2. 회신 방법
   - 엑셀 파일의 행마다 아래 3가지 기재 후, 엑셀과 증빙 파일을 회신 메일에 첨부
   - 문제여부: '문제있음' 또는 '문제없음' 중 하나
   - 소명 내용: 해당 건에 대한 설명
   - 증빙 파일1, 2, …: 첨부한 증빙 파일의 이름(확장자 포함), 행마다 1개 이상
     · 칸이 부족하면 '증빙 파일3'처럼 열 추가
     · 한 파일이 여러 행의 증빙이면 같은 파일 이름 반복 기재 가능

3. 회신 기한: 본 메일 발송일로부터 7일 이내 17시(현지시간)

※ 첨부파일 유의사항
   - 압축 파일, 비밀번호 설정 파일 첨부 불가
   - 사진은 메일 본문·엑셀에 붙여넣지 말고 파일로 첨부
   - 엑셀·PPT 안에 파일·링크 삽입 불가

기타 문의사항이 있으시면 별도 문의하여 주시기 바랍니다.

감사합니다.

--------------------------------------------------

[English]

Hello. This is the Management Advisory Team.

The following anomaly was identified in the payment rate. We request that you review the details and provide an explanation. Please refer to the attached Excel file and reply within 7 days of the date this email was sent, by 17:00 (local time).

1. Anomaly identified
   - Scope: 1 item
   - Standard: The value registered in the DB and the value in the file (document) should be the same.
   - Finding: The DB value and the file value appear to differ for the item below.
   - PAY_RATE (payment rate)
     1) DB value: ITEM:0.2%, 0.85% / File value: C7: 1.85%
     2) Reason: The Mobile and Computer rates registered in the DB (0.2%, 0.85%) differ from the rate in the document (1.85%).

2. How to reply
   - Fill in the 3 items below for each row of the Excel file, then attach the Excel file and supporting files to your reply
   - 문제여부 (Issue): either '문제있음' (issue) or '문제없음' (no issue)
   - 소명 내용 (Explanation): explanation for the case
   - 증빙 파일1, 2, … (Supporting files): name of each attached supporting file (with extension), at least one per row
     · If more cells are needed, add columns such as '증빙 파일3'
     · If one file supports several rows, the same file name may be repeated

3. Reply due: Within 7 days of the date this email was sent, by 17:00 (local time)

※ Attachments
   - No compressed or password-protected files
   - Attach photos as files; do not paste them into the email body or Excel
   - No embedded files or links in Excel or PowerPoint files

Please contact us separately if you have any questions.

Thank you.

## 확인 필요
- 입력에서 대상 법인을 찾지 못해 제목과 서두에서 뺌
- PAY_RATE 의 뜻(지급 요율)은 항목 이름과 사유로 추정함
````
