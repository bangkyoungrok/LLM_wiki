# 법인코드(COM_CD) 참고표

기존 시나리오 조회에서 사용자가 국가·지역·법인명으로 법인을 말했을 때 `COM_CD` 값을 찾는 표다. 이전 `execute_scenario` 도구의 법인코드 참고자료를 옮긴 것이다.

- 법인명(예: `SEVT`)이나 코드(예: `C5H2`)를 말하면 그대로 쓴다.
- 국가명을 말하면 묻지 않고 그 국가의 법인 코드를 모두 넣는다. 아래 「여러 법인이 있는 국가」에 있으면 그 행의 법인 전부다. 넣은 법인은 답변에 밝힌다.
- 표에 없는 국가·법인이면 찾지 못했다고 알리고 코드를 직접 받는다.

## 여러 법인이 있는 국가

| 국가 | 법인 |
|:--|:--|
| 네덜란드 | C4N6(SEACE), C4B0(SELS), C4B1(SEBN), C4C0(SEO) |
| 베트남 | C500(SEV-H), C530(SAVINA), C5H0(SEV), C5H2(SEVT), C5H3(SEHC) |
| 말레이시아 | C520(SEMA), C5F0(SME) |
| 싱가포르 | C540(SESP), C54H(SAPL) |
| 인도 | C550(SIEL), C552(SRI-Bangalore) |
| 인도네시아 | C570(SEIN), C571(STIN) |
| 중국 | C620(SSEC), C621(SSEC(E)), C680(TSEC), C6E0(BST), C6F0(TSTC), C6H0(SESC), C6K0(SSET), C6S0(SCRC), C630(SCIC), C633(SRC-Guangzhou), C634(STMC), C635(SRC-Shenzhen), C670(SEHZ) |
| 사우디아라비아 | C711(SESAR), C7B1(SEBN-Riyadh) |
| 이스라엘 | C713(SEIL), C717(Corephotonics), C432(SRIL) |
| 대한민국 | C100(SEC), C1E0(삼성전자서비스), C1E1(SSVCS), C1L0(삼성전자판매), C1T0(삼성전자로지텍), C1X0(삼성메디슨) |
| 일본 | C230(SRJ), C290(SEJ) |
| 미국 | C310(SEA), C340(SRA), C355(SEHA), C360(SII), C3A0(SELA-M) |
| 멕시코 | C350(SAMEX), C390(SEM), C394(SEM-P) |
| 독일 | C440(SEHG), C460(SEG) |
| 폴란드 | C4D0(SEPOL), C4N1(SEPM) |
| 오스트리아 | C4L0(SEAS), C4L1(SEAD) |
| 남아프리카공화국 | C720(SSA), C721(SSAP) |
| 터키 | C750(SETK), C751(SETK-P) |
| 파나마 | C810(SELA-P), C814(SEPA) |
| 러시아 | C941(SERC), C970(SRR), C990(SERK) |

## 전체

| COM_CD | 법인 | 국가 |
|:--|:--|:--|
| C4N2 | SEGR | 그리스 |
| C4N6 | SEACE | 네덜란드 |
| C500 | SEV-H | 베트남 |
| C520 | SEMA | 말레이시아 |
| C530 | SAVINA | 베트남 |
| C540 | SESP | 싱가포르 |
| C54H | SAPL | 싱가포르 |
| C550 | SIEL | 인도 |
| C552 | SRI-Bangalore | 인도 |
| C560 | SEAU | 호주 |
| C565 | SENZ | 뉴질랜드 |
| C570 | SEIN | 인도네시아 |
| C571 | STIN | 인도네시아 |
| C5A0 | TSE | 태국 |
| C5A1 | LSE | 라오스 |
| C5B3 | SEPCO | 필리핀 |
| C5F0 | SME | 말레이시아 |
| C5G2 | SRBD | 방글라데시 |
| C5H0 | SEV | 베트남 |
| C5H2 | SEVT | 베트남 |
| C5H3 | SEHC | 베트남 |
| C610 | SEHK | 홍콩 |
| C620 | SSEC | 중국 |
| C621 | SSEC(E) | 중국 |
| C680 | TSEC | 중국 |
| C6A0 | SET | 대만 |
| C6E0 | BST | 중국 |
| C6F0 | TSTC | 중국 |
| C6H0 | SESC | 중국 |
| C6K0 | SSET | 중국 |
| C6S0 | SCRC | 중국 |
| C701 | SEWA | 나이지리아 |
| C702 | SEEA | 케냐 |
| C710 | SGE | 아랍에미리트 |
| C711 | SESAR | 사우디아라비아 |
| C712 | SEEG | 이집트 |
| C713 | SEIL | 이스라엘 |
| C714 | SETN | 튀니지 |
| C715 | SEPAK | 파키스탄 |
| C717 | Corephotonics | 이스라엘 |
| C100 | SEC | 대한민국 |
| C1E0 | 삼성전자서비스 | 대한민국 |
| C1E1 | SSVCS | 대한민국 |
| C1L0 | 삼성전자판매 | 대한민국 |
| C1T0 | 삼성전자로지텍 | 대한민국 |
| C1X0 | 삼성메디슨 | 대한민국 |
| C230 | SRJ | 일본 |
| C290 | SEJ | 일본 |
| C310 | SEA | 미국 |
| C330 | SECA | 캐나다 |
| C340 | SRA | 미국 |
| C350 | SAMEX | 멕시코 |
| C355 | SEHA | 미국 |
| C360 | SII | 미국 |
| C390 | SEM | 멕시코 |
| C394 | SEM-P | 멕시코 |
| C3A0 | SELA-M | 미국 |
| C430 | SEUK | 영국 |
| C432 | SRIL | 이스라엘 |
| C440 | SEHG | 독일 |
| C460 | SEG | 독일 |
| C470 | SEIB | 스페인 |
| C480 | SEF | 프랑스 |
| C490 | SEH | 헝가리 |
| C493 | SECZ | 체코공화국 |
| C4A0 | SEI | 이탈리아 |
| C4B0 | SELS | 네덜란드 |
| C4B1 | SEBN | 네덜란드 |
| C4B6 | SEROM | 루마니아 |
| C4C0 | SEO | 네덜란드 |
| C4D0 | SEPOL | 폴란드 |
| C4E0 | SEP | 포르투갈 |
| C4F0 | SENA | 스웨덴 |
| C4L0 | SEAS | 오스트리아 |
| C4L1 | SEAD | 오스트리아 |
| C4L2 | SESG | 스위스 |
| C4M0 | SESK | 슬로바키아 |
| C4M6 | SEB | 라트비아 |
| C4N1 | SEPM | 폴란드 |
| C630 | SCIC | 중국 |
| C633 | SRC-Guangzhou | 중국 |
| C634 | STMC | 중국 |
| C635 | SRC-Shenzhen | 중국 |
| C670 | SEHZ | 중국 |
| C720 | SSA | 남아프리카공화국 |
| C721 | SSAP | 남아프리카공화국 |
| C750 | SETK | 터키 |
| C751 | SETK-P | 터키 |
| C770 | SELV | 요르단 |
| C780 | SEMAG | 모로코 |
| C7B1 | SEBN-Riyadh | 사우디아라비아 |
| C810 | SELA-P | 파나마 |
| C812 | SEVEN | 베네수엘라 |
| C813 | SAMCOL | 콜롬비아 |
| C814 | SEPA | 파나마 |
| C820 | SEDA | 브라질 |
| C830 | SEASA | 아르헨티나 |
| C831 | SEASA-Asuncion | 파라과이 |
| C850 | SECH | 칠레 |
| C860 | SEPR | 페루 |
| C941 | SERC | 러시아 |
| C962 | SEUC | 우크라이나 |
| C970 | SRR | 러시아 |
| C981 | SECE | 카자흐스탄 |
| C990 | SERK | 러시아 |
| C983 | SEUZ | 우즈베키스탄 |