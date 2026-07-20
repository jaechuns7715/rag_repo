# NOVON Knowledge Packs

NOVON AI가 전문자료를 근거로 답할 수 있도록 배포하는 제품용 지식팩
카탈로그입니다. 앱에서는 `문서 → 전문 지식팩`에서 확인할 수 있습니다.

## 저장소 구조

- `catalog.json`: NOVON이 읽는 기계 판독 카탈로그
- `packs/`: 10MB 이하의 소형 배포 ZIP
- `manifests/`: ZIP 해시, 원본 버전 및 빌드 결과
- `licenses/`: 자료별 출처와 재배포 근거
- `tools/`: 재현 가능한 지식팩 빌드 도구
- `docs/`: 제품 배포 및 검수 계획

대용량 ZIP은 GitHub Releases 또는 NOVON HTTPS 서버에 게시합니다. 카탈로그
항목은 `availability: "available"`, HTTPS `download_url`, 최종 ZIP의
`sha256`이 모두 있어야 앱에서 다운로드할 수 있습니다. 다운로드 후에도 NOVON은
ZIP 내부 문서 해시, 경로 안전성, 라이선스 허용목록과 공식 채널 서명을 검사합니다.

## 현재 다운로드 가능

- USDA 식품·영양 기초 데이터 2026.4.0
  - USDA FoodData Central Foundation Foods 2026-04-30
  - 유효 식품 객체 363건
  - CC0-1.0
  - 원본 영문명과 수치 보존, 한국어 검색 보조어 및 안전 안내 추가

## 원격 카탈로그

NOVON 제품은 기본적으로 아래 공식 GitHub 카탈로그를 조회하고, 네트워크가
없거나 GitHub에 연결할 수 없으면 설치파일에 포함된 카탈로그로 돌아갑니다.
별도 운영 서버를 사용할 때만 환경변수로 주소를 재정의합니다.

```text
NOVON_KNOWLEDGE_CATALOG_URL=https://raw.githubusercontent.com/jaechuns7715/rag_repo/main/catalog.json
```

AI Hub 원본, AutoRAG 평가 코퍼스, API 키, 개인정보, 비밀 서명키와 재배포
권한이 확인되지 않은 문서는 이 저장소와 제품 ZIP에 포함하지 않습니다.
