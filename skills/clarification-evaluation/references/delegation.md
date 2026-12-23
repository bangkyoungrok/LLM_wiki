# sub-agent 위임

sub-agent 는 이 대화를 보지 못하므로 prompt 에 필요한 것을 모두 넣는다. 돌려받은 결과는 그대로 쓴다. 두 sub-agent 가 있다: `check-lister`(**점검 목록 생성**, 2단계), `check-verifier`(**점검 수행**, 3단계 — 점검 항목 1개당 1개).

## check-lister — 점검 목록 생성

모든 호출에서 맡긴다. **첨부 값은 넘기지 않는다** — `check-lister` 는 첨부 파일명 목록만 받고 첨부를 읽지 못한다(`kb_*` 도구 없음).

위임 prompt:

```
소명 대상 항목: <식별 키(법인·거래선·문서번호·기간), 점검 수치, 이 건의 문제(anomaly_data 필드가 가리키는 불일치·사항) — 이 문제 1개의 주장만 분해한다>
소명 요구 요지: <요청 메일 중 이 건의 문제에 대응하는 확인 요청 부분만. 요청 메일이 다른 불일치 항목을 함께 요구해도 그 항목은 넣지 않는다. 없으면 「없음」>
clarification_content: <소명 내용 원문>
회신 이메일 소명 서술: <회신 본문의 소명 서술 문단. 없으면 「없음」>
소명인 인용 목록: <본문에서 인용한 파일명·문서번호>
첨부 파일명 목록: <anomaly_data 의 attachment_1~n, thread 의 attachments name — 파일명만. 첨부 값은 없다>
```

돌려받는 것: 점검 목록(주장 1개 = 항목 1개, 질문 형태). 항목을 추가·삭제하지 않는다. 「미응답」이 오면 그대로 미응답 처리한다.

## check-verifier — 점검 수행 (항목당 1개)

점검 목록을 받은 뒤 **점검 항목 1개마다 `check-verifier` 1개**를 만들어 맡긴다. 한 sub-agent 는 자기 항목 하나만 검증한다. 항목은 독립이므로 한 응답에 여러 위임을 동시 진행할 수 있다. **첨부 읽기는 `check-verifier` 가 한다** — main 은 첨부 값을 추출해 넘기지 않고, 점검 항목·소명 대상 항목·이메일 서술·첨부 파일명 목록만 넘긴다. 각 `check-verifier` 는 자기 항목에 필요한 첨부를 `kb_read_pages`(위치 확인 필요 시 `kb_search_pages`)로 직접 읽고, 인용 파일 존재·값 대조를 함께 판정한다.

위임 prompt (항목 1개당):

```text
점검 항목: <항목 1개 — 번호 | 점검 항목 질문 | 원 출처 | 유형>
소명 대상 항목: <식별 키, 점검 수치, 이 건의 문제 — 첨부 값·이메일 서술은 이 문제(식별 키 + 불일치 항목)에 대응하는 값만>
이 항목에 관계되는 이메일 서술: <이 항목과 대응된 문장만>
첨부 파일명 목록: <anomaly_data 의 attachment_1~n, thread 의 attachments name — 파일명만. 필요한 첨부는 kb_read_pages 로 직접 읽는다>
```

돌려받는 것: 항목 1개의 판정(통과·실패·판정 불가), 확인한 근거(첨부 값이면 파일명 + 위치) 또는 모순 위치(양쪽 값), 인용 파일 대조 결과(정상 / 증빙 미제출 / 미참조 첨부), 사유, 확인 필요. main 이 모든 항목을 모아 집계를 내고 `judge-criteria.md` 「판정」으로 verdict 를 정한다. 항목 판정을 뒤집지 않는다.

## 공통

- 위임 순서: 1) main — 입력 확인(1단계) → 2) `check-lister` — 점검 목록(2단계) → 3) main — 항목 1개마다 `check-verifier` 위임(동시 진행 가능, 첨부 읽기는 check-verifier 가), 판정을 모아 집계(3단계) → 4) main — 판정 도출·최종 JSON(4단계).
- **한 호출 = `anomaly_data` 1건의 문제 1개.** main 은 요청 메일·이메일에서 이 건의 문제(anomaly_data 필드가 가리키는 불일치 항목 + 식별 키)에 대응하는 서술만 위임 prompt 에 넣고, 요청 메일의 다른 불일치 항목은 다른 건의 것이므로 prompt 에 넣지 않는다. sub-agent 는 그 문제와 무관한 값을 판정 근거로 쓰지 않는다.
- sub-agent 는 verdict 를 내지 않는다. 최종 판정과 JSON 은 main 의 몫이다(`answer-format.md`).
- sub-agent 는 다른 agent 에게 재위임하지 않는다.
- 실패 재위임: 결과 없으면 같은 prompt 로 1회만 재위임한다. 그것도 실패하면 그 항목을 main 이 직접 판정하고, 그 사실을 `reasoning` 에 밝힌다.
- 상한: sub-agent 마다 응답 12회 이내. `check-verifier` 는 `judge-criteria.md` 「점검 수행」만 읽는다. `check-verifier` 의 `kb_read_pages` 는 첨부당 10회, `kb_search_pages` 는 5회 안팎, `check-lister` 는 `kb_*` 도구를 쓰지 않는다.
