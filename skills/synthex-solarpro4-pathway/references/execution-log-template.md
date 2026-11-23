# SynthEx × Solar Pro 4 — 실행 로그 템플릿

작업 실행 후 아래 형식으로 실행 기록을 저장한다.
모든 항목은 실제 실행 결과로 채워야 한다.

---

```
╔══════════════════════════════════════════════════════════════════╗
║     SynthEx × Solar Pro 4 — {대상분자} 합성 경로 탐색 실행 로그      ║
╚══════════════════════════════════════════════════════════════════╝

【실행 메타데이터】
  실행 일시    : YYYY-MM-DD HH:MM:SS UTC
  실행 세션 ID : (OpenCode 세션 ID)
  실행 모델    : upstage/solar-pro4 (Solar Pro 4, Upstage)
  작업 디렉토리 : (실제 작업 디렉토리)
  작업 ID      : YYYYMMDD-{slug}-{cas4자리}
  출력 파일    : {work_id}-{slug}-pathway-analysis.md / .log

【SynthEx 연결 상태】
  SynthEx 코드    : (미공개 / 공개됨) — GitHub: schwallergroup/synthex
  SynthEx API     : (존재하지 않음 / 존재함 + 엔드포인트)
  연결 방식       : (직접 실행 / 방법론 참조 / API 호출)
  실패 사유       : (해당시 기재)

【단계별 실행 기록】
  [Step 1] YYYY-MM-DD HH:MM | 대상 분자 정보 확인
    · 입력: 명칭, SMILES, CAS, 제약조건
    · 결과: (✅/❌) 내용

  [Step 2] YYYY-MM-DD HH:MM | SynthEx 방법론 및 GitHub 정보 검색
    · websearch: "SynthEx synthesis planner"
    · webfetch: GitHub, arXiv 논문
    · 결과: (✅/❌) 내용

  [Step 3] YYYY-MM-DD HH:MM | SynthEx ↔ Solar Pro 4 연결 방식 결정
    · 판단 근거: (코드 상태, API 존재 여부 등)
    · 결정: (직접 실행 / 방법론 참조 / 기타)

  [Step 4] YYYY-MM-DD HH:MM | 대상 분자 정보 웹 검색 (구조, 물리적 성질 등)
    · 출처: (Wikipedia, PubChem 등 URL)
    · 결과: (✅/❌) 내용

  [Step 5] YYYY-MM-DD HH:MM | 역합성 전략 생성 (StrategyGenerator 단계)
    · 전략 수: N개
    · 내용: (각 전략 간략 설명)

  [Step 6] YYYY-MM-DD HH:MM | 경로별 반응식·시약·조건 구축 (RouteBuilder 단계)
    · 경로 수: N개
    · 내용: (각 경로 반응식 요약)

  [Step 7] YYYY-MM-DD HH:MM | 경로별 비판 평가 (Critic 단계)
    · 평가 항목: 화학적 타당성, 전구체 입수, 안전, 부반응, 정제, 규모확장, 녹색화학
    · 결과: (경로별 판정)

  [Step 8] YYYY-MM-DD HH:MM | 최종 비교 및 추천 (Analysis 단계)
    · 추천 경로: (경로명)
    · 판정 근거: (단계 수, 수율, 입수 용이성, 안전 등)
    · 리스크 플래그: (내용)

  [Step 9] YYYY-MM-DD HH:MM | 결과 보고서 생성
    · 파일: {path}
    · 크기: {bytes}바이트
    · 내용: (요약)

  [Step 10] YYYY-MM-DD HH:MM | 실행 로그 생성
    · 파일: {path}
    · 크기: {bytes}바이트

【사용 도구 및 출처】
  · OpenCode Solar Pro 4 (기본 실행 모델)
  · websearch: (사용 쿼리 목록)
  · webfetch: (방문 URL 목록)
  · 참고 문헌:
    - Armstrong et al. (2026), arXiv:2608.07454 — SynthEx 논문
    - (추가 문헌)

【성공·실패 요약】
  ✅ 성공 (N건):
    1. (내용)
    2. ...

  ❌ 실패 (N건):
    1. (내용)
    2. ...

【후속 작업 권고】
  1. (권고 내용)
  2. ...
```

---

## 로그 작성 규칙

1. **타임스탬프**: 모든 단계에 실제 실행 시각을 기입한다.
2. **상태 아이콘**: ✅ 성공, ❌ 실패, ⚠️ 조건부 성공 (부분 성공)
3. **출처 명시**: websearch/webfetch로 접근한 URL을 모두 기재한다.
4. **SynthEx 상태 정확히 기재**: 코드 미공개 여부는 반드시 명시한다.
   (2026년 말 기준: GitHub 코드 미공개 — "The code is not here yet")
5. **실패 원인 명확히**: API 미존재, 코드 미공개, 권한 오류 등 원인을 구체화한다.
6. **파일 경로 전체 기재**: 생성된 파일의 절대 경로를 로그에 포함한다.
