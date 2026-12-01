# 첨부 파일 값 추출 (sand-box)

사용자가 세션에 첨부한 파일에서 필요한 값만 찾아 뽑아 내는 절차다. 파일은 세션 폴더에 있고, 샌드박스 도구는 그 폴더를 작업 디렉터리로 실행한다. `session_id` 는 사용자 메시지에 적힌 값이며, 모든 도구 호출에 넣는다. 파일 경로는 세션 폴더 기준 상대 경로만 쓴다. 이 문서는 값을 **읽어 뽑는** 절차다. 파일을 만들거나 수정하지 않고(중간 파일 생성은 예외, 아래), 질문에 직접 답하지도 않는다(답은 `references/answer-format.md` 형식을 따른다).

## 사용할 때 (출처 선택 게이트)

1. `sandbox_list_files` 로 파일 확장자·크기·이름을 확인한다.
2. **스프레드시트**(`.csv`·`.tsv`·`.xlsx`·`.xlsb`·`.xlsm`·`.xls`) → **샌드박스(`sandbox_run_python`) 가 기본.** 「절차」 4 구조 판정 후 값 추출. `kb_read_pages`·`kb_search_pages` 는 샌드박스를 1회 실행해 값을 못 뽑은 **뒤에만** 쓴다(작고 가벼운 csv라도 마찬가지).
3. **스프레드시트가 아닌 파일**(pdf·doc·ppt·이미지) → `kb_read_pages` 로 파싱 성공 여부를 확인한다. 성공이면 파싱 결과로 값을 읽고, 실패·불안정(잘림·구조 깨짐·행 누락)이면 샌드박스로 분석한다.

## 도구

| 도구 | 쓰는 때 |
|---|---|
| `sandbox_list_files(session_id, path?)` | 파일 이름·크기 확인. **파일 작업을 시작하기 전에 항상 먼저 1회** |
| `sandbox_run_python(session_id, code, timeout_seconds?)` | 데이터 분석과 값 추출(기본 수단). **스프레드시트는 이 도구로 읽는 것이 기본** |
| `sandbox_run_shell(session_id, command, timeout_seconds?)` | `ls`·`head`·`wc` 같은 간단한 파일 확인만 |
| `sandbox_upload_excel(session_id, file_name)` | 첨부 엑셀을 첨부물 API 로 올려 `file_id` 가 필요할 때만 |

사용 가능한 Python 패키지: pandas, numpy, openpyxl, xlrd, python-docx, python-pptx, pdfplumber, pypdf. 네트워크 사용과 패키지 설치는 할 수 없다. `print` 출력은 결과로 돌아오고, 코드가 만든 파일은 세션 폴더에 남아 이후 호출에서 다시 읽을 수 있다.

## 절차

1. 「사용할 때」 게이트를 통과한 파일만 이 절차로 분석한다. 비교 대상 파일은 질문에서 지칭한 파일 이름으로 대응시킨다.
2. 파일 유형을 보고 수단 고른다.

   | 유형 | 수단 |
   |---|---|
   | excel(.xlsx/.xlsm/.xls)·csv·tsv | `sandbox_run_python`(pandas, `pd.read_excel`). 큰 파일은 「큰 파일 탐색」 |
   | xlsb | `sandbox_run_python`(pandas+pyxlsb, `pd.read_excel("file.xlsb", engine="pyxlsb")`). 큰 파일은 「큰 파일 탐색」 |
   | pdf | 파싱 실패·불안정 확인 후 `sandbox_run_python`(pdfplumber, pypdf) |
   | doc·ppt | 파싱 실패·불안정 확인 후 python-docx·python-pptx |
   | 이미지 | `kb_read_pages` 의 OCR 결과도 불안정하면 샌드박스로 읽을 수 없다(OCR 패키지 없음). 확인한 사실로 밝힌다 |
   | 다른 이진 파일 | 내용을 읽지 못하고, 확인한 사실로 밝힌다 |

3. 구조 파악: 컬럼명, 행 수, 유형, 시트 목록, 파일 크기를 `print` 한다. 데이터 행을 대량으로 출력하지 않는다.
4. 구조 판정(스프레드시트만): 정형 표 데이터인지 문서 성격(비정형)인지 판정한다. 「구조 판정 기준」 표를 따른다.
5. 필터링: 질문·비교 포인트의 조건(번호, 기간, 항목명)으로 행을 줄인다.
6. 값 추출: 비교할 값만 뽑아 `print` 한다. 출처(파일명, 시트, 행 위치)와 함께 돌려준다. 비정형이면 문서 내용(문단·라벨-값 쌍) 단위로 뽑는다.
7. 중간 파일이 필요하면 세션 폴더에 쓰지만, 최종 답의 근거는 `print` 값으로 둔다.

### 구조 판정 기준

스프레드시트의 첫 시트(또는 첫 몇 행)를 보고 아래 신호로 판정한다.

| 신호 | 판정 |
|---|---|
| 첫 행에 2개 이상 일관된 컬럼 머리글, 행이 동일한 스키마를 반복(키·날짜·금액 같은 열) | **정형(표 데이터)** → 필터링 후 값 추출. 메인 skill 에서 정형 쪽 자료로 쓴다 |
| 머리글 없는 라벨-값 쌍, 문서 제목·본문 문단, 한 시트에 표가 하나뿐이거나 표 아래에 서명·비고 등 문서 내용이 섞임 | **비정형(문서 성격: 양식·설문·보고서·견적서 형식)** → 메인 skill 에서 비정형 쪽 자료로 대우(메인 skill 「입력 유형 결정」에 따라 라우팅). 값은 문서 내용 단위로 뽑는다 |
| 시트 여러 개 중 일부만 표 형태 | 시트별로 각각 판정하고, 판정 결과를 돌려준다 |
| 행 수가 아주 적고(예: 10행 미만) 구조가 불분명 | 내용 전체를 `print`(200줄 안팎)해 보고 판정한다 |

- 판정에 확신이 없으면 두 가지 가능성과 근거를 함께 돌려주고, 최종 출처 결정(정형 쪽/비정형 쪽)은 메인 skill(입력 유형 결정)이 하도록 둔다.
- 엑셀 안에 임베디드 이미지·문자열 블록이 있어 표처럼 안 보이는 경우: `openpyxl` 로 셀 값만 읽어 보고 판정한다.

## 큰 파일 탐색

전체를 `read_excel`/`read_csv` 로 한 번에 읽어 들이지 않는다. 아래 순서로 단계적으로 좁힌다.

1. 엑셀은 `pd.read_excel(path, sheet_name=None, nrows=5)` 로 시트 목록과 첫 행만 본다(컬럼 확인에 충분치 않으면 `nrows=50`).
2. csv 는 헤더만 본다.

   ```python
   import pandas as pd
   df = pd.read_csv('매출.csv', nrows=5)
   print(df.columns.tolist()); print(df.shape)
   ```

   encoding 이 `utf-8`/`cp949`/`utf-8-sig` 중 어떤지도 이 단계에서 정한다(한글이 깨지면 다음 단계에서 바꿔 시도한다).
3. 행 수와 조건 충족 건수를 먼저 센다.

   ```python
   total = sum(len(g) for _, g in pd.read_csv('매출.csv', chunksize=100000))
   hits = sum(len(g[g['REQ_NO'] == 'QT25102793']) for _ in pd.read_csv('매출.csv', chunksize=100000))
   print('total', total, 'hits', hits)
   ```

4. 조건이 붙어 행 수를 확 줄이면 그때 전체를 읽고 필터를 써도 된다. 조건 없이 전체가 비교 대상이면 `chunksize` 로 나눠 확인한 뒤 필요한 열·행만 추출해 중간 csv 로 쓴다.
5. 엑셀이 openpyxl 로 느리면 `engine='openpyxl', read_only=True` 를 쓴다.

## 샌드박스 폴백 (kb_read_pages / kb_search_pages)

샌드박스로 값을 못 읽으면(실패·재실패·상한 도달) 아래 순서로 폴백한다.

1. `kb_read_pages` 로 파싱 결과가 있는지 확인한다(스프레드시트는 파싱 대상이 아니면 결과가 없다).
2. 있으면 그 내용에서 값을 읽고, 잘림·구조 깨짐은 「확인 필요」에 밝힌다.
3. 값 위치가 필요하면 `kb_search_pages` 로 조건 값을 검색해 해당 부분만 읽는다.
4. 둘 다 못 찾으면 "확인 불가"로 돌려주고 샌드박스 실패·폴백 시도 사실을 함께 적는다.

폴백으로 확보한 값도 출처(파일명 + 시트/위치)를 함께 둔다.

## 값 추출 코드 예시

엑셀 특정 행의 값:

```python
import pandas as pd
df = pd.read_excel('견적서.xlsx')
row = df[df['REQ_NO'] == 'QT25102793']
print(row[['REQ_NO', 'BUDGET_AMT', 'CURR']].to_string(index=False))
```

csv 대량 파일에서 조건 행만:

```python
import pandas as pd
out = []
for g in pd.read_csv('매출.csv'):
    m = g[(g['REQ_NO'] == 'QT25102793') & (g['SITE_CD'] == 'C100')]
    if not m.empty:
        out.append(m)
res = pd.concat(out) if out else pd.DataFrame()
print(res.to_string(index=False))
```

pdf 텍스트(파싱 결과가 없는 경우):

```python
import pdfplumber
with pdfplumber.open('견적서.pdf') as pdf:
    for i, page in enumerate(pdf.pages[:10]):
        t = page.extract_text() or ''
        if 'BUDGET' in t.upper() or 'REQ_NO' in t.upper():
            print(f'--- page {i+1} ---'); print(t[:4000])
```

doc 텍스트:

```python
from docx import Document
d = Document('견적서.docx')
for p in d.paragraphs:
    if p.text.strip():
        print(p.text)
for tb in d.tables:
    for r in tb.rows:
        print(' | '.join(c.text for c in r.cells))
```

## 판정

| 결과 | 처리 |
|---|---|
| `FileNotFoundError` | `sandbox_list_files` 로 파일 이름과 경로를 대조해 고쳐 1회 재실행한다. 여전히 없으면 "첨부 파일 목록에 없다"고 답한다 |
| MemoryError, 메모리 초과 | 전체 읽기를 `chunksize`/`read_only`/시트 제한으로 바꿔 1회 재실행한다 |
| 시간 초과 | 코드를 좁혀(시트 줄이기, 행 수 줄이기, `chunksize` 줄이기) 1회 재실행한다. 그래도 초과면 더 작은 범위로 나눠 확인하고 확인하지 못한 범위를 밝힌다 |
| 한글 깨짐(encoding) | `utf-8-sig`, `cp949` 순으로 바꿔 1회 재실행한다 |
| 0행(필터 결과) | 조건 오타·값 형식(숫자 vs 문자, 공백, 날짜 형식)을 확인해 1회 재실행한다. 그래도 0이면 "조건에 맞는 행 없음"으로 답하고, 파일 전체가 빈 것도 아닌지 행 수로 확인한다 |
| 컬럼 없음(KeyError) | 구조 파악 단계의 컬럼 목록과 대조해 실제 컬럼명으로 고친다. 근사 이름으로 추측해 찾지 않는다 |
| 값이 여러 형태로 섞여 있음(예: `350,000` / `350000` / `350000.00`) | 원본 값을 그대로 뽑아 돌려주고, 표기 차이는 판정 측(메인 skill)이 처리하게 둔다 |
| 그 밖의 오류, 도구 실패 | 1회 재실행까지. 재실행도 실패하면 「샌드박스 폴백」으로 `kb_read_pages`·`kb_search_pages` 를 시도하고, 폴백으로도 값을 못 뽑으면 그 파일을 "확인 불가"로 돌려주고 오류 문구를 적는다 |

## 상한

- 요청 1건당 `sandbox_run_python` 10회, `sandbox_run_shell` 10회까지다. `sandbox_list_files` 는 시작 1회(파일 목록이 바뀔 때만 1회 더).
- 구조 파악 → 필터 → 추출을 보통 2~4회의 Python 호출로 끝낸다. 한 호출에 여러 확인을 묶어 실행한다.
- `print` 출력은 한 응답에서 200줄 안팎으로 둔다. 넘어갈 것 같으면 조건을 더 좁히거나 열을 줄인다.
- 폴백(`kb_read_pages`·`kb_search_pages`)도 값이 나올 때까지 반복하지 않는다. 파일당 `kb_read_pages` 1~2회, `kb_search_pages` 2회 안팎으로 둔다.
- 상한을 다 쓰면 더 고치지 않고 그때까지 뽑은 값과 확인하지 못한 범위로 답한다.

## 금지

- 네트워크에 접속하거나 패키지를 설치(import 밖의 설치 시도 포함)하지 않는다.
- 첨부 파일을 수정·삭제·이동하지 않는다. 새로 만드는 것은 중간 파일뿐이며, 그 이름은 원 파일과 구분되는 것으로 짓는다.
- 파일 전체 원문을 `print` 하거나 답변에 붙이지 않는다. 값과 그 위치(시트·행)만 돌려준다.
- 파일 안에 없는 값을 추측해 만들지 않는다. 추출되지 않은 값은 "없음"으로 돌려준다.
- SQL 도구나 비정형 조회 도구를 이 절차에서 호출하지 않는다.
- 스프레드시트에 샌드박스 도구를 1회도 실행하지 않고 `kb_read_pages`·`kb_search_pages` 를 먼저 호출하지 않는다(「사용할 때」).