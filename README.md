# 감사 질문 생성 Agent Wiki

시나리오 생성 에이전트에 넣을 감사 질문(freestyle 은 여러 건, 나머지 모드는 1건)을 만드는 에이전트의 Wiki 다. 지침(`AGENTS.md`)과 모드별 skill(`skills/`)을 담는다. sub-agent 는 없다. OKF 문서(`okf/`)는 실행 환경에 있는 것을 쓴다.

## 모드

| 모드 | 하는 일 | 따르는 파일 |
|---|---|---|
| `top-down` | 테이블 1개와 그 업무에서 누가 어떤 통제를 피해 사고를 낼지 따져 질문을 만든다 | `skills/topdown-question-generation/SKILL.md` |
| `bottom-up` | 테이블 1개의 구조에서 함께 맞아야 할 기록이 어긋나는 현상을 찾아 질문을 만든다 | `skills/bottomup-question-generation/SKILL.md` |
| `variant` | 기존 시나리오 1건의 조건을 바꿔 질문을 만든다 | `skills/variant-question-generation/SKILL.md` |
| `freestyle` | 도메인 정보를 보고 서로 다른 질문을 여러 건 만든다 | `skills/freestyle-question-generation/SKILL.md` |
| `drilldown` | 직전 단계 결과와 유효성 검증 결과를 보고 더 좁힐지 정하고 드릴다운 질문을 만든다 | `skills/drilldown-question-generation/SKILL.md` |

## 구성

```
AGENTS.md                                  지침
skills/topdown-question-generation/        top-down 질문
skills/bottomup-question-generation/       bottom-up 질문
skills/variant-question-generation/        variant 질문
skills/freestyle-question-generation/      freestyle 질문
skills/drilldown-question-generation/      드릴다운 질문
```

## 고칠 때

- 파일 경로는 맨 위 폴더부터 쓴다. 예: `skills/topdown-question-generation/SKILL.md`, `okf/domains/index.md`
- 상한은 `AGENTS.md` 「상한」 표에만 쓴다.
- 출력 JSON 은 시나리오 생성 에이전트의 입력이다. 키를 바꾸면 그쪽도 함께 확인한다.
- drilldown 의 `validation_md` 는 시나리오 생성의 검증 결과다. 판정 이름을 바꾸면 그쪽도 함께 확인한다.