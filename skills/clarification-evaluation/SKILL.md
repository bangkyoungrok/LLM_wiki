---
name: clarification-evaluation
description: 소명해야 하는 항목과 소명 자료(이메일 본문 + 소명 내용 + 첨부 파일)를 받아 소명의 정당·정합을 회의적으로 평가하고 verdict·reasoning JSON 1개를 내는 스킬이다. 점검 목록은 `check-lister` sub-agent 가, 항목별 검증은 점검 항목 1개당 `check-verifier` sub-agent 1개가 맡고(`references/delegation.md`), main agent 가 판정을 도출한다. 출력 형식은 `references/answer-format.md`.
---

# clarification-evaluation

감사 대상자가 낸 소명(설명) 자료를 회의적으로 검증한다. 주장의 기본값은 「입증되지 않음」이다 — 첨부·이메일 값으로 뒷받침되지 않으면 실패다. 소명 불성립을 부정행위 확정으로 단정하지 않는다.

**자료원은 소명 자료와 이메일 스레드뿐이다.**

```
1 입력 확인 → 2 점검 목록 생성(check-lister 위임) → 3 점검 수행(항목당 check-verifier) → 4 판정·JSON
```

## 입력

백엔드가 초기 테이블을 읽어 생성한 JSON 1개다. 형식은 백엔드 고정이므로 에이전트가 바꾸지 않는다.

| 키 | 필수 | 내용 |
|---|---|---|
| `mode` | 예 | `analysis` (고정값) |
| `anomaly_data` | 예 | 소명 대상 1건: 소명 대상 값들(식별 키 법인·거래선·문서번호·기간 등, 점검 수치, **이 건의 문제** — 필드 이름이 가리키는 불일치·사항. 예: `CURR DB값`·`CURR 파일값` 필드 → 이 건의 문제는 CURR 불일치) + `is_problem`(소명인 자기 판정) + `clarification_content`(소명 내용) + 증빙 `attachment_1`~`attachment_{n}`(개수 가변) |
| `scenario_md` | 아니요 | 소명 대상 시나리오 설명(배경 파악용) |
| `thread` | 아니요 | 이메일 스레드: `from`·`to`·`cc`·`date`·`subject`·`body`·`attachments`(`name`) |
| 첨부 파일 | 아니요 | 증빙 문서(pdf·doc·ppt·이미지), 스프레드시트(csv·xlsx·xlsb 등) |

`anomaly_data` 없거나 비어 있으면 `UNVERIFIABLE` 로 종료한다. 소명 요구에 대한 소명이 없으면(미응답) `UNJUSTIFIED` 다.

**평가 대상은 입력 받은 `anomaly_data` 1건의 문제다.** `anomaly_data` 의 필드가 **이 건의 문제**(어떤 불일치·사항인지)를 정한다 — 예: `CURR DB값`/`CURR 파일값` 필드만 있으면 이 건의 문제는 CURR 불일치다. 식별 키(문서번호 등)는 여러 건이 공유할 수 있으므로 식별 키만으로 범위를 정하지 말고, **`anomaly_data` 필드가 가리키는 불일치 항목**으로 범위를 정한다. 요청 메일이 여러 불일치 항목(CURR·AMT·POSTING_DT 등)을 함께 요구해도 그중 `anomaly_data` 필드에 대응하는 항목만 평가한다 — 나머지 항목은 다른 건(다른 호출)의 문제다. 이메일 본문·첨부(예: 한 엑셀)에서 이 문제와 무관한 다른 건의 내용·값은 평가하지 않는다.

## 단계별 레퍼런스

| 단계 | 문서 |
|---|---|
| 2. 점검 목록 생성 | `references/delegation.md` (`check-lister` 위임) |
| 3. 점검 수행 | `references/delegation.md` (`check-verifier` 위임), `references/judge-criteria.md` |
| 4. 판정·JSON | `references/answer-format.md` |

## 하는 순서

1. 입력 확인: `anomaly_data` 와 소명 내용이 있는지 확인한다. 첨부 파일은 확장자로 분류하고, `anomaly_data` 에서 **이 건의 문제**(필드가 가리키는 불일치·사항)와 식별 키(법인·거래선·기간·문서번호), 점검 수치를 파악한다. **이 건의 문제가 평가 대상이다** — 요청 메일이 다른 불일치 항목을 함께 요구해도 그 항목은 다른 건의 문제이므로 넘겨받지 않은 것으로 본다.
2. 점검 목록 생성: `check-lister` 에게 맡긴다(`references/delegation.md`). 소명 대상 항목(식별 키, **이 건의 문제**), 소명 요구 요지(**요청 메일 중 이 건의 문제에 대응하는 부분만** — 다른 불일치 항목은 넣지 않는다), `clarification_content` 원문, 회신 이메일 소명 서술, **첨부 파일명 목록만**(첨부 값은 넣지 않는다)을 넘긴다. 돌려받은 목록은 모두 이 건의 문제에 관한 주장이어야 한다.
3. 점검 수행: 점검 항목 1개마다 `check-verifier` 1개에게 맡긴다(`references/delegation.md`). 점검 항목, 소명 대상 항목, 이메일 서술, **첨부 파일명 목록**을 넘긴다. 항목은 독립이므로 여러 위임을 동시에 진행할 수 있다. 항목별 판정(통과·실패·판정 불가)을 모아 집계를 낸다.
4. 판정·JSON: 집계를 `references/judge-criteria.md` 「판정」에 넣어 verdict 를 정하고(실패 1건 이상 → `UNJUSTIFIED`, 실패 없음 + 판정 불가 있음 → `UNVERIFIABLE`, 전부 통과 → `JUSTIFIED`) `references/answer-format.md` 대로 verdict·reasoning JSON 1개를 낸다.

## 지킬 것

- main-agent는 첨부 파일이나 자료를 조회하지 않는다. sub-agent에게 맡긴다.
- `anomaly_data` 1건의 감사 요청 값(식별 키, 점검 수치, 문제 필드)을 고치지 않는다.
- `anomaly_data` 1건에 포함된 건만 평가한다. 이메일·첨부·요청 메일에 다른 건(다른 항목·다른 불일치 항목)의 내용이 섞여 있어도 그것을 평가 대상에 쓰거나 점검 항목으로 만들지 않는다.
- 첨부 파싱 실패를 성공으로 쓰지 않는다.
- 소명인이 쓰지 않은 값을 만들지 않는다.
- 불성립 판정은 「추가 확인 대상」으로만 쓴다.
