# 법인·사이트 코드 참고표

기존 시나리오 조회에서 사용자가 국가·지역·법인명으로 법인을 말했을 때 `SITE_CODE`(일부 단계는 `COMPANY_CODE`) 값을 찾는 표다. `TI_BQMS010_INFA_SITE` 에서 DS 사이트(`DS_SITE='Y'`)만 뽑았다.

- 사이트명·법인 약칭(예: `SAS`, `SCS`)이나 코드(예: `C380`, `6S1A`)를 말하면 그 행을 쓴다.
- 국가·도시명을 말하면 묻지 않고 그 국가·도시의 사이트를 모두 넣는다. 넣은 사이트는 답변에 밝힌다.
- 조건은 각 문서 9.1 「법인 컬럼」에 맞춰 건다. `SITE_CODE` 면 `SITE_CODE` 열 값을, `COMPANY_CODE` 면 `COMPANY_CODE` 열 값을 쓴다.
- 표에 없는 국가·법인이면 `TI_BQMS010_INFA_SITE` 에서 `SITE_CODE_NM_KO LIKE '%…%'` 로 찾고, 그래도 없으면 찾지 못했다고 알리고 코드를 직접 받는다.

| 국가 | 사이트명(SITE_CODE_NM_KO) | SITE_CODE | COMPANY_CODE |
|:--|:--|:--|:--|
| 대한민국 | [DS] HQ KOREA | DS10 | C100 |
| 일본 | [SJC_DSJ] Sales JPN | 201A | C201 |
| 미국 | [SHI_DSA] Sales USA | C31H | C31H |
| 미국 | [SSI_DSA] Sales USA | C320 | C320 |
| 미국 | [SAS] Plant USA Austin | C380 | C380 |
| 독일 | [SSEG_DSE] Sales German | 450A | C450 |
| 영국 | [SCSC] R&D UK Cambridge | 4P4A | C4P4 |
| 인도 | [SIEL_DSSEA] Sales India | 550L | C550 |
| 베트남 | [SVS] Plant Vietnam | 5J1A | C5J1 |
| 중국 | [SESS] Plant China Suzhou | 640A | C640 |
| 중국 | [SSS_DSC] Sales China Shanghai | 6G0A | C6G0 |
| 중국 | [SSS_DSC] Sales China Shenzhen | 6G0B | C6G0 |
| 중국 | [SSS_DSC] Sales China Beijing | 6G0C | C6G0 |
| 중국 | [SSCR] R&D China Suzhou | 6Q0A | C6Q0 |
| 중국 | [SSCR] R&D China Hangzhou | 6Q0B | C6Q0 |
| 중국 | [SCS] Plant China Xian | 6S1A | C6S1 |
| 중국 | [SRCX] R&D China Xian | 6S1B | C6S1 |
| 중국 | [TSLED] Plant China Tianjin | E61A | E610 |
| 대만 | [SET_DSC] Sales Taiwan | 6A0B | C6A0 |
| 이스라엘 | [SIRC] R&D Israel | C760 | C760 |