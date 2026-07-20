# NOVON 지식팩 카탈로그 및 배포 계획

작성일: 2026-07-20

## 1. 설치 계층

| 계층 | 설치 방식 | 목표 |
|---|---|---|
| Core | 최초 설치파일에 동봉 | 네트워크 없이 바로 쓸 수 있는 소형·고빈도 지식 |
| Recommended | NOVON 지식팩 화면에서 선택 다운로드 | 경영·노무·세무·한국어 등 사용자군별 자료 |
| Optional | 필요할 때만 다운로드 또는 승인된 API 연동 | 의학 논문, 법령, 개발 문서 등 대용량·고변경 자료 |
| Developer | 개발 PC에만 보관 | AutoRAG 평가셋과 AI Hub 원본 |

Core 후보 합계는 약 53MB로 잡았다. 이 수치는 가공 후 예상치이며 실제 문서 선정·압축·청킹 전에는 확정값이 아니다.

## 2. 목록

| 지식팩 | 계층 | 예상 용량 | 배포 판단 |
|---|---:|---:|---|
| NOVON 사용·문제해결 가이드 | Core | 3MB | NOVON 자체 제작 후 공식 서명하여 동봉 |
| 한국 생활 필수 정보 | Core | 15MB | 문서별 공공누리 1유형·공공영역만 선별 |
| 안전·응급 행동요령 | Core | 10MB | 공공누리 1유형 자료만 선별, 의료 진단 대체 경고 |
| 한국어 핵심 어휘·표현 | Core | 25MB | 한국어기초사전의 고빈도 경량판 |
| 한국어기초사전 전체 | Recommended | 약 100MB | 선택 다운로드 |
| 소상공인·창업 실무 | Recommended | 약 50MB | 기준일·공고 만료일을 표시하여 주기 갱신 |
| 근로·노무 기초 | Recommended | 약 40MB | 최신성 경고와 버전 관리 필수 |
| 세무·신고 기초 | Recommended | 약 50MB | 과세기간별 별도 버전 |
| 개인·사업장 사이버보안 | Recommended | 약 45MB | KISA 등 문서별 재배포 조건 확인 |
| USDA 식품·영양 기초 | Recommended | 약 10MB | CC0 Foundation Foods 경량판 |
| 대한민국 현행 법령 | Optional | 로컬 정책에 따라 변동 | 법제처 공동활용 승인 후 API 동기화, 임의 ZIP 동봉 금지 |
| 고혈압 OA 논문 | Optional | 약 120MB | PMC OA 중 CC0·CC BY·공공영역 문서만 선별 |
| 당뇨 OA 논문 | Optional | 약 120MB | 동일 조건, 질환별 분리 다운로드 |
| Python 공식 문서 | Optional | 약 30MB | PSF 라이선스 고지·변경사항 표시 검토 후 게시 |
| AI Hub 평가 원본 | Developer | 제품 미포함 | 별도 재배포 권한 없이는 개발 PC에서만 사용 |

기계 판독 목록은 `knowledge-packs/catalog.json`이 단일 원본이다.

## 3. 라이선스 판정 근거

- 공공누리 제1유형은 출처표시 조건으로 상업적 이용과 변경이 가능하다. 다만 실제 문서에 제1유형 표시가 있는지 문서별로 저장해야 한다.
  - https://www.copyright.or.kr/gov/nuri/guide/index.do
  - https://www.mcst.go.kr/site/s_open/kogl/koglType.jsp?pTab=02
- 한국어기초사전은 공공누리 제1유형 조건과 출처표시 하에 이용할 수 있다고 국립국어원이 안내한다.
  - https://krdict.korean.go.kr/
- 국가법령정보 공동활용 데이터는 신청·승인 후 사용해야 하므로 현재는 파일 동봉 대상이 아니다.
  - https://open.law.go.kr/LSO/information/guide.do
- PMC 전체가 재배포 가능한 것은 아니다. OA Subset의 상업 이용 허용 그룹에서도 문서별 라이선스를 확인하고, 자동 수집은 공식 FTP/OAI/API만 이용한다.
  - https://pmc.ncbi.nlm.nih.gov/tools/openftlist/
  - https://pmc.ncbi.nlm.nih.gov/about/copyright/
- USDA FoodData Central은 CC0 1.0으로 공개된다. 2026-04 Foundation Foods JSON 원본 ZIP은 약 459KB이며, 설명·인용·한국어 별칭을 넣은 NOVON 가공팩은 약 10MB 이하를 목표로 한다.
  - https://fdc.nal.usda.gov/
  - https://fdc.nal.usda.gov/download-datasets/
- Python 문서는 PSF License이며 저작권 고지 보존과 파생 변경 요약이 필요하다.
  - https://docs.python.org/3/license.html

## 4. GitHub·자체 서버 배포

1. GitHub Release 또는 HTTPS 서버에 서명된 ZIP을 게시한다.
2. 같은 서버의 `catalog.json` 항목에 `availability: "available"`, `download_url`, `sha256`을 기록한다.
3. NOVON 설치 환경에 `NOVON_KNOWLEDGE_CATALOG_URL`을 지정한다.
4. 카탈로그와 ZIP 호스트가 다르면 `NOVON_KNOWLEDGE_PACK_HOSTS`에 허용 호스트를 지정한다.
5. 앱은 HTTPS·호스트·512MB 제한·카탈로그 SHA256을 먼저 확인하고, ZIP 내부 문서 해시·라이선스·Ed25519 공식서명을 다시 확인한 뒤 설치한다.

원격 카탈로그가 끊겨도 이미 설치된 팩과 기본 동봉 팩은 오프라인으로 계속 작동한다.

## 5. 실제 콘텐츠 제작 전 게이트

- 문서 URL, 제목, 발행기관, 기준일, 라이선스 표시 화면을 증빙으로 저장
- 본문 속 제3자 사진·도표·인용문은 제외하거나 별도 권리 확인
- 의료·법률·세무 팩에는 기준일과 전문 자문 대체 불가 안내 표시
- 공식 팩용 Ed25519 개인키는 빌드 PC 또는 CI 비밀 저장소에만 두고 저장소에 커밋하지 않음
- 카탈로그 게시 전 원본 URL 재검사, 해시 생성, QA 표본검사, 서명, 오프라인 설치 테스트 수행

