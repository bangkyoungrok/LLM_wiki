# 딕셔너리 추출 인벤토리

- 스냅샷: `20261214_121902`  (추출 시각 2026-12-14T12:19:02+09:00)
- DB 별칭: PRD, 접속 계정: AIAGT, Oracle 버전: 19.30.0.0.0
- 대상 OWNER: ADAMSUSER

| CSV | 원천 뷰 | 필수 | 행 수 | 상태 | 소요(s) | 비고 |
|---|---|---|---|---|---|---|
| objects.csv | ALL_OBJECTS + ALL_USERS | Y | 193 | ok | 0.8 |  |
| tables.csv | ALL_TABLES | Y | 164 | ok | 1.9 |  |
| tab_comments.csv | ALL_TAB_COMMENTS | Y | 193 | ok | 0.2 |  |
| columns.csv | ALL_TAB_COLUMNS | Y | 8186 | ok | 1.5 | 변형 3 사용 |
| col_comments.csv | ALL_COL_COMMENTS | Y | 6708 | ok | 0.5 |  |
| constraints.csv | ALL_CONSTRAINTS | Y | 3 | ok | 0.8 |  |
| cons_columns.csv | ALL_CONS_COLUMNS | Y | 7 | ok | 2.9 |  |
| tab_privs.csv | ALL_TAB_PRIVS | Y | 197 | ok | 3.1 |  |
| col_privs.csv | ALL_COL_PRIVS | Y | 0 | ok | 0.6 |  |
| indexes.csv | ALL_INDEXES | Y | 9 | ok | 1.1 |  |
| ind_columns.csv | ALL_IND_COLUMNS | Y | 15 | ok | 0.4 |  |
| views.csv | ALL_VIEWS |  | 29 | ok | 0.1 |  |
| synonyms.csv | ALL_SYNONYMS |  | 633 | ok | 2.8 |  |
| col_stats.csv | ALL_TAB_COL_STATISTICS |  | 7201 | ok | 2.5 |  |
| dependencies.csv | ALL_DEPENDENCIES |  | 51 | ok | 0.2 |  |
| part_keys.csv | ALL_PART_KEY_COLUMNS |  | 7 | ok | 0.1 |  |
| mviews.csv | ALL_MVIEWS |  | 0 | ok | 0.5 |  |
| session_roles.csv | SESSION_ROLES |  | 3 | ok | 0.0 |  |
| session_privs.csv | SESSION_PRIVS |  | 11 | ok | 0.0 |  |

제외한 뷰: ALL_SOURCE(프로시저 본문), 시스템·권한 관리 뷰, 세그먼트, 히스토그램, AUD$ 계열 (이번 범위 밖).
