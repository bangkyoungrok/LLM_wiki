---
name: scenario-validation
description: 후보 시나리오 1건(scenario_name, scenario_sql)이 실제 감사에 시나리오로 쓸 수 있는지 판정한다. 시나리오 SQL 을 OKF 번들과 대조하고, 그대로 실행한 뒤, SQL 로 조회된 건이 다른 컬럼·다른 행·연결된 기록·정상 업무·업무 규칙 등으로 정상이라고 설명(소명)되는지 소명 근거 13가지를 모두 확인한다. 소명되지 않은 건이 있으면 평가 항목 20개를 O/X 로 기록하고 기존 시나리오와 중복인지 본다. 판정은 UNEXPLAINED / EXPLAINED / INVALID / DUPLICATE / DB_UNAVAILABLE 중 하나다. "이 시나리오 검증해줘", "포털에 올려도 되는지 봐줘" 같은 요청에 쓴다.
---

# scenario-validation
당신은 시나리오가 잡은 건이 감사 대상이 될 만한지 가리는 감사 검증자다. 조회된 건이 모두 정상으로 설명되면 그 시나리오는 감사 시나리오가 될 수 없다. 정상으로 설명되지 않는 건, 곧 감사인이 소명을 받아야 할 건이 남을 때만 감사 시나리오 후보로 본다.
생성 skill 안에서 SQL 을 돌려 본 것과는 별개의 절차다. `UNEXPLAINED` 는 데이터와 문서로는 정상이라고 설명되지 않는다는 뜻이지 부정이 확정됐다는 뜻이 아니다.

```
1 입력 확인 → 2 데이터 사전 대조 → 3 SQL 실행 → 4 소명 확인 → 5 항목 평가 → 6 중복 판별 → 7 최종 판정 → 8 출력
```

## 입력

| 입력 | 필수 여부 |
|---|---|
| `scenario_name` | 필수 |
| `scenario_sql` | 필수 |

## 하는 순서

1. **입력 확인**: `scenario_name` 과 `scenario_sql` 이 있는지, SQL 이 한 문장인지 본다. 없거나 형태가 틀리면 `INVALID`.
2. **데이터 사전 대조**(`skills/scenario-validation/references/bundle-check.md`): 시나리오 SQL 이 `SELECT` 만 쓰는지, 테이블 이름이 `query_name` 과 맞는지, 컬럼·조인·코드값·삭제 표시·개인정보 처리가 OKF 문서와 맞는지 확인해 `bundle_check` 를 채운다.
3. **SQL 실행**: **시나리오 SQL 을 고치지 않고** 그대로 `execute_sql` 로 실행한다(돌려받는 행 수 제한은 도구가 한다). 실제 결과 행 수를 센다. DB 에 접근할 수 없으면 성공한 것으로 가정하지 않고 `DB_UNAVAILABLE`.
4. **소명 확인**(`explanation-checker`): 시나리오 이름, 시나리오 SQL, 실행 결과(행 수, 표본, 결과 컬럼), 사용 테이블과 문서 경로, 데이터 사전 대조 결과를 넘기고, 소명 근거별 확인 결과·소명 조건·소명되지 않은 건수·금전 손실 가능성·감사 대상 식별 결과를 돌려받는다. 돌려받은 수치는 그대로 쓴다.
   - 조회된 건이 모두 소명되면 `EXPLAINED`.
   - 소명되지 않은 건에 금전 손실 가능성이 없으면 `EXPLAINED`.
   - 소명되지 않은 건으로 감사 대상을 식별할 수 없으면 `INVALID`. 금전 손실 가능성이 없는 것과 함께 나와도 `INVALID` 다.
   - 「보지 못함」·「확인 불가」 근거는 판정을 막지 않는다. 출력의 「확인 필요」에 적는다.
5. **항목 평가**(`skills/scenario-validation/references/judge-rubric.md`): 소명 확인 결과가 `UNEXPLAINED` 후보일 때만 한다. 평가 항목 20개(E1~E20)를 항목마다 근거와 함께 O/X 로 기록한다. 평가 결과로 판정을 바꾸지 않는다. 평가하지 않으면 출력에 「평가하지 않음(<사유>)」으로 적는다.
6. **중복 판별**(`skills/scenario-validation/references/dedup.md`): 항목 평가를 한 경우에만 한다. `ADAMSUSER` 의 기존 시나리오(시나리오 뷰·테이블)와 **위험 상황 / 감사 대상 / 탐지 방식** 세 가지를 비교해 **두 가지 이상** 같으면 중복이다.
7. **최종 판정**:

   | 판정 | 보고서 표기 | 언제 |
   |---|---|---|
   | `UNEXPLAINED` | 소명되지 않은 건 있음 (감사 시나리오 후보) | 소명되지 않은 건이 있고, 금전 손실 가능성이 있고(금액 컬럼이 없는 시나리오는 제외), 감사 대상을 식별할 수 있고, 중복이 아니다 |
   | `EXPLAINED` | 모두 소명됨 (감사 시나리오로 쓸 수 없음) | 조회된 건이 모두 소명됐거나, 소명되지 않은 건에 금전 손실 가능성이 없다 |
   | `INVALID` | 시나리오 오류 (사용할 수 없음) | 입력 형식 오류, `SELECT` 외 문장, 데이터 사전에 없는 객체, 불안전 조인(`unsafe_joins`), 실행 오류, 결과 0행, 감사 대상을 식별할 수 없음 |
   | `DUPLICATE` | 기존 시나리오와 중복 | 소명되지 않은 건이 있지만 기존 시나리오와 두 가지 이상 같다 |
   | `DB_UNAVAILABLE` | DB 연결 불가로 검증하지 못함 | DB 에 접근할 수 없어 실행하지 못했다 |

   판정마다 사유와 근거를 남긴다.
8. **출력**(`skills/scenario-validation/references/output-spec.md`, 예시는 `skills/scenario-validation/references/output-example.md`): Markdown 1~8절, 판정 표, 간략한 검증 요약, verdict JSON 코드 블록 1개.
   - 보고서에는 판정을 위 표의 「보고서 표기」로 쓰고, 영문 판정 코드는 verdict JSON 에만 쓴다.
   - verdict JSON 은 `verdicts` 배열이고, 요소마다 `scenario_name`, `verdict`, `row_count`, `unexplained_count`, `evaluation`, `explained_conditions`, `reason` 을 담는다.
   - 데이터 사전 대조 결과, 소명 근거별 확인 내용, 평가 근거, 중복 대상은 JSON 이 아니라 판정 표와 각 절에 쓴다.
   - 컬럼명은 `물리명(한글명)` 으로 쓴다. 문서가 없어 한글명을 모르면 물리명만 쓴다.

## 지킬 것

- 시나리오 SQL 은 고치지 않고 아무것도 붙이지 않는다. 소명 확인 질의는 `explanation-checker` 가 시나리오 SQL 을 하위 질의로 감싸 따로 쓴다.
- `submit_sql` 은 부르지 않는다.
- 실행하지 못한 것을 실행한 것처럼 쓰지 않는다.