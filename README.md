# 감사 에이전트 Wiki

감사 에이전트가 읽는 지침(AGENTS), 기술(skills), sub-agent 정의, 도메인 정보(`domain_knowledge/`)를 담는다. OKF 문서(`okf/`)는 이 브랜치에 없고, 실행 환경에 있는 것을 쓴다.

## 판

같은 skill·sub-agent 파일을 쓰고, 에이전트 파일만 다르다.

| 판 | 에이전트 파일 | 하는 일 |
|---|---|---|
| scenario | `AGENTS-scenario.md` | 감사 시나리오 생성(Top-down·Bottom-up·Variant), 시나리오 검증, 데이터 질문 답변 |
| freestyle | `AGENTS-freestyle.md` | 감사 시나리오 생성(Freestyle, 사용자 요청 기반), 시나리오 검증, 데이터 질문 답변 |
| t2s | `AGENTS-t2s.md` | 데이터 질문 답변만 (조회·집계·목록·구조) |
| structured | `AGENTS-structured.md` | 정형-비정형 데이터 조회·비교, 정형 파일 단독 분석 (샌드박스) |
| question | `AGENTS-question.md` | 시나리오 생성 에이전트에 넣을 감사 질문 생성(Top-down·Bottom-up·Variant·Freestyle·Drilldown) |
| email | `AGENTS-email.md` | 이상징후 소명 요청 메일 초안(request)·재소명 메일 초안(reply) 작성 |
| clarification | `AGENTS-clarification.md` | 소명해야 하는 항목(행)과 소명 자료(이메일 + 소명 내용 + 첨부)의 정당성·정합성 평가 |

## 구성

| 경로 | scenario | freestyle | t2s | structured | question | email | clarification |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `okf/` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `domain_knowledge/` | ✓ | ✓ | ✓ | ✓ | | | ✓ |
| `skills/sql-query/` | ✓ | ✓ | ✓ | ✓ | | | |
| `sub-agents/term-grounding/` | ✓ | ✓ | ✓ | ✓ | | | |
| `sub-agents/schema-linker/` | ✓ | ✓ | ✓ | | | | |
| `sub-agents/topdown-hypothesizer/` | ✓ | | | | | | |
| `sub-agents/bottomup-anomaly-explorer/` | ✓ | | | | | | |
| `sub-agents/explanation-checker/` | ✓ | ✓ | | | | | |
| `skills/topdown-scenario-generation/` | ✓ | | | | | | |
| `skills/bottomup-scenario-generation/` | ✓ | | | | | | |
| `skills/variant-scenario-generation/` | ✓ | | | | | | |
| `skills/freestyle-scenario-generation/` | | ✓ | | | | | |
| `skills/scenario-validation/` | ✓ | ✓ | | | | | |
| `skills/audit-report/` | ✓ | ✓ | | | | | |
| `sub-agents/index-matcher/` | | | | ✓ | | | |
| `sub-agents/compare-worker/` | | | | ✓ | | | |
| `skills/structured-unstructured-comparison/` | | | | ✓ | | | |
| `skills/topdown-question-generation/` | | | | | ✓ | | |
| `skills/bottomup-question-generation/` | | | | | ✓ | | |
| `skills/variant-question-generation/` | | | | | ✓ | | |
| `skills/freestyle-question-generation/` | | | | | ✓ | | |
| `skills/drilldown-question-generation/` | | | | | ✓ | | |
| `skills/explanation-request-email/` | | | | | | ✓ | |
| `sub-agents/check-lister/` | | | | | | | ✓ |
| `sub-agents/check-verifier/` | | | | | | | ✓ |
| `skills/clarification-evaluation/` | | | | | | | ✓ |

## 쓰는 법

- scenario: 위 표에서 scenario 에 표시된 폴더와 `AGENTS-scenario.md` 를 쓴다.
- freestyle: 위 표에서 freestyle 에 표시된 폴더와 `AGENTS-freestyle.md` 를 쓴다.
- t2s: 위 표에서 t2s 에 표시된 폴더와 `AGENTS-t2s.md` 만 가져간다.
- structured: 위 표에서 structured 에 표시된 폴더와 `AGENTS-structured.md` 만 가져간다.
- question: 위 표에서 question 에 표시된 폴더와 `AGENTS-question.md` 만 가져간다.
- email: 위 표에서 email 에 표시된 폴더와 `AGENTS-email.md` 만 가져간다.
- clarification: 위 표에서 clarification 에 표시된 폴더와 `AGENTS-clarification.md` 만 가져간다.

실행 환경이 `AGENTS.md` 라는 이름만 읽으면 `AGENTS-*.md` 의 이름을 `AGENTS.md` 로 바꾼다.

## zip 만들기

`scripts/build_agent_zip.py` 를 실행하면 판별로 필요한 파일만 골라 `dist/` 폴더에 zip 을 만든다. zip 안에서는 `AGENTS-<판>.md` 가 `AGENTS.md` 로 이름을 바꿔 들어간다.

```bash
python scripts/build_agent_zip.py --all
```

| arg | 의미 |
|---|---|
| `--all` | 모두 만들기 |
| `--scenario` | scenario 만 |
| `--freestyle` | freestyle 만 |
| `--t2s` | t2s 만 |
| `--structured` | structured 만 |
| `--question` | question 만 |
| `--email` | email 만 |
| `--clarification` | clarification 만 |

## 고칠 때

- 각 판마다 함께 쓰는 파일(`domain_knowledge/`, `skills/sql-query/`, `sub-agents/schema-linker/`, `sub-agents/term-grounding/`)은 한 번 고치면 모든 판에 똑같이 적용된다.
- 판마다 다른 내용은 `AGENTS-*.md` 에만 쓴다.
- 시나리오 SQL 쓰는 법은 `AGENTS-scenario.md`·`AGENTS-freestyle.md` 「시나리오 SQL」 절에 있다. 함께 쓰는 파일에는 특정 판에만 쓰는 내용을 넣지 않는다.
- 파일 경로는 맨 위 폴더부터 쓴다. 예: `skills/sql-query/SKILL.md`, `sub-agents/schema-linker/SKILL.md`, `okf/wiki/normal-patterns.md`