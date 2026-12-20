# SynthEx × Solar Pro 4 — 아스피린 합성 경로 탐색 보고서
# ※ 본 보고서는 SynthEx 실행 결과가 아닙니다 — 문헌 + Solar Pro 4 추론 기반

**작업 ID**: 20261118-aspirin-v2-782  
**작업 일시**: 2026-11-18  
**실행 모델**: Solar Pro 4 (Upstage, upstage/solar-pro4)  
**사용 스킬**: synthex-solarpro4-pathway (rev. 2026-11-18, SKILL.md 기반)  
**작업 디렉토리**: C:\Users\DS  
**이전 보고서 (v1, 덮어쓰지 않음)**: 20261118-aspirin-782-pathway-analysis.md

---

## 0. SynthEx 실행 상태 (먼저 읽을 것)

### 확인된 사실
- SynthEx GitHub: https://github.com/schwallergroup/synthex
- README 원문: "The code is not here yet." (코드 미공개 명시)
- 논문: Armstrong et al. (2026), arXiv:2608.07454 (2026-08-07 게재)
- SynthAtlas: https://synthatlas.epfl.ch

### 확인되지 않은 사실 (확인 또는 부인하지 않음)
- SynthEx를 Solar Pro 4에서 실행하는 방법 (Solar 어댑터, 설정, 실행 명령) — 확인되지 않음
- SynthEx 공개 API 존재 여부 — 확인하거나 부인하지 않음
- SynthEx 코드 공개 시점, 라이선스 상태 등 — 확인되지 않음

### 결론
"실행 불가"라고 단정하지 않는다. 확인된 것은 제공된 Solar 어댑터·설정·실행 명령을 확인하지 못했다는 것뿐이며, 그 이유로 "미공개라서"라고 단정하지 않는다. 실행 방법이 확인되지 않아 이 세션에서는 SynthEx를 실행하지 않았다.

### SynthEx 경로 탐색 수행 여부
- SynthEx 경로 탐색: 미수행
- 사유: 제공된 Solar 어댑터·설정·실행 명령을 확인하지 못함 (실행 방법 미확인)
- 실패 유형: A: 설정 오류 (실행환경 — SynthEx 실행 명령 미확인)
- 중단 단계: Step 2 — SynthEx 공개 정보 확인
- 원문 상태: "제공된 Solar 어댑터·설정·실행 명령을 확인하지 못함"
- 근거 파일: https://github.com/schwallergroup/synthex (README 원문 확인)

---

## 1. 사전 확인: OpenCode 설정 상태

| 확인 항목 | 결과 | 근거 파일 |
|---|---|---|
| OpenCode 설정 파일 존재 | 존재 | C:\Users\DS\.config\opencode\opencode.json (read 확인) |
| model 필드 | "upstage/solar-pro4" | 위 파일 line 475 |
| Solar Pro 4 baseURL | http://127.0.0.1:11435/v1 (upstage provider) | 위 파일 line 8 |
| API 키 환경변수 이름 | 미확인 (값 확인하지 않음) | 이름 존재 여부만 확인 대상, 값은 읽지 않음 |
| Solar Pro 4 세션 연결 | 정상 작동 (이 응답 생성 완료) | — |

설정 오류 (유형 A) 판단: Solar Pro 4 세션 연결 정상, 설정 파일 오류 없음. 단, SynthEx 실행 방법(어댑터·설정·명령) 미확인 → 아래 0절 및 3절 참조.

---

## 2. API 키 기록

- Solar Pro 4 연결은 OpenCode 로컬 서버(http://127.0.0.1:11435/v1)가 관리.
- API 키 값: 확인하지 않음. 어떤 출력물에도 기재하지 않음.
- API 키 환경변수 이름: 이 실행에서 특정 변수명을 확인하지 않음. (존재 여부만 확인 대상, 값은 읽지 않음.)
- 키 값 노출 판단 시: 즉시 기록 중단, 값 제거, "[인증 관련 오류 — 키 값 생략]"으로 대체.

---

## 3. 대상 분자 정보

명칭   : 아스피린 (Aspirin / Acetylsalicylic acid / Acetylsalicylsaeure)
IUPAC  : 2-(acetyloxy)benzoic acid
분자식  : C9H8O4
분자량  : 180.16 g/mol (출처: Wikipedia 등 여러 문헌)
CAS    : 50-78-2
SMILES : CC(=O)OC1=CC=CC=C1C(=O)O
구조   : 벤젠 고리, 1번 위치 -COOH(카르복실기), 2번 위치 -O-CO-CH3(아세틸 에스터)

---

## 4. 문헌 출처 기반 경로 요약
# ※ 모든 경로·수율·조건은 SynthEx 결과가 아님 — 문헌 출처 또는 Solar Pro 4 추론만 포함

### 경로 1: 살리실산 + 아세트산 무수물 직접 O-아세틸화
# ※ 문헌 출처 있음 + Solar Pro 4 추론 — SynthEx 결과 아님

반응식 (출처: 여러 실험실 매뉴얼):
o-HO-C6H4-COOH (살리실산) + (CH3CO)2O (아세트산 무수물)
  --[H2SO4 또는 H3PO4 촉매]-->
o-CH3COO-C6H4-COOH (아세틸살리실산 = 아스피린) + CH3COOH (아세트산 부산물)

출처별 조건 (출처 있는 범위만 기재. 출처 없는 항목 = 미확보):

| 항목 | UCSC CHEM 8M (PDF) | Montpellier Vogel | STUBA | Chem21Labs (UofC) | Wardisiani | Columbia C2507 | LibreTexts |
|---|---|---|---|---|---|---|---|
| 살리실산 양 | ~200 mg | 10 g | 2.5 g | ~3 g | 2 g | 2.0 g | 다양함 |
| 아세트산 무수물 | 2 mL | 14 mL (약 15 g) | 5 mL | 6 mL | 5 mL | 5 mL (0.05 mol) | — |
| 촉매 | H3PO4 2방울 | H2SO4 5방울 | H2SO4 2방울 | H2SO4 18M 약 1/4 mL | H3PO4 85% 10방울 | H2SO4 conc. 5방울 | H2SO4 / H3PO4 |
| 온도 | 물중탕 끓는점 (약 100도) | 물중탕 50-60도 | 실온->70-80도 자가발열 | 실온 (가열 없음) | 물중탕 끓는점 | 90도 | 물중탕 (온도 명시 없음) |
| 반응 시간 (가열) | 5분 | 15분 | 12-15분 + 교반 20분 | 실온 15분 | 고체 용해 시까지 | 10분 | 10-15분 (명시 없음) |
| 냉각·물 첨가 | 냉각 후 물 1 mL (ac quench) | 물 150 mL, 여과 | 물 25 mL | 얼음물 35 mL | 물 20방울 | 냉각 후 물 (재결정 용매) | 냉각 후 물 (명시 없음) |
| 재결정 용매 | 별도 절차 | 아세트산:물 1:1, 또는 EtOH:물 30:75 mL | 별도 절차 | EtOH 10 mL + 물 25 mL (50-70도) | 별도 절차 | 별도 절차 | 증류수 또는 EtOH:물 |
| 수율 | 미확보 (실험실별 상이) | 약 13 g (10 g 살리실산 기준, 수율 % 명시 없음) | 미확보 (실험실별) | 미확보 (실험실별) | 미확보 (실험실

출처 URL:
- UCSC CHEM 8M PDF: https://bpb-us-e1.wpmucdn.com/sites.ucsc.edu/dist/9/291/files/2023/04/Experiment-5-Synthesis-of-Aspirin.pdf
- Montpellier Vogel: https://tice.ac-montpellier.fr/ABCDORGA/Famille/Tp/ENGaspir.html
- STUBA: https://www.fchpt.stuba.sk/dokumenty/docs/ualch/ChemIQSoc/Organicka_a_farmaceuticka_chemia/EN/Preparation_of_acetylsalicylic_acid.pdf
- Chem21Labs (UofC): https://www2.chem21labs.com/labfiles/uofc_glaspirin_lab.pdf
- Wardisiani: https://wardisiani.com/Documents/Labs/lab36synthesisofaspirin.pdf
- Columbia C2507: https://www.columbia.edu/itc/chemistry/chem-c2507/navbar/aspirin.pdf
- LibreTexts: https://chem.libretexts.org/Ancillary_Materials/Laboratory_Experiments/Wet_Lab_Experiments/Organic_Chemistry_Labs/Experiments/1:_Synthesis_of_Aspirin_(Experiment)

---

### 경로 2: 페놀 → 콜베-슈미트 반응 → 살리실산 → 아세틸화
# ※ 문헌 출처 있음 + Solar Pro 4 추론 — SynthEx 결과 아님

반응식 (출처: Wikipedia, Kolbe-Schmitt reaction):
C6H5OH (페놀) + NaOH → C6H5ONa (나트륨 페녹사이드) + H2O
C6H5ONa (건조) + CO2 (고압, 120-130도) → 나트륨 살리실레이트
나트륨 살리실레이트 + H2SO4 (산성 작업) → o-HO-C6H4-COOH (살리실산) + Na2SO4
그 후 경로 1의 아세틸화 단계 적용.

콜베-슈미트 반응 조건 (출처 있는 범위만. 출처 없는 항목 = 미확보):

| 항목 | Wikipedia | PMC (2024) | RSC Sustainability (2023) | Z. Naturforsch (2002) | future4200.com |
|---|---|---|---|---|---|
| CO2 압력 | 80-100 atm (85 bar) | 2-3 MPa에서 반응, 0.5-1 MPa는 반응 없음 | 약 85 bar, 최대 18시간 | 80-130 atm 범위에서 큰 영향 없음 | 80-94 atm |
| 온도 | 120-130도 | 408 K (135도) 실험, 363 K 이하 반응 없음 | 약 125도 | 120-130도 | 120-130도 |
| 반응 시간 | 수 시간 (4-18시간) | 1-3시간 | 최대 18시간 | (명시 없음) | 수 시간 |
| 나트륨 페녹사이드 상태 | 건조 고체 | 건조 필요 (수분 시 페놀 역반응) | 건조 필요 | 건조 필요 | 건조 필요 |
| 수율 | 거의 정량적 (거의 100%) — 고전적 조건 | SA 11.4-47.8% (조건에 따라) | 고전환율 (약 99%) | (계산값 기반) | 거의 정량적 |
| ortho 선택성 | NaOH 계에서 ortho 우수 | — | — | — | — |

참고: 수율 수치는 출처·조건·반응기 크기에 따라 크게 다름. 단일 수치를 보편적 수율로 쓰지 않음.

출처 URL:
- Wikipedia Kolbe-Schmitt: https://en.wikipedia.org/wiki/Kolbe%E2%80%93Schmitt_reaction
- PMC 2024: https://pmc.ncbi.nlm.nih.gov/articles/PMC11640782/
- RSC Sustainability 2023: https://pubs.rsc.org/su/article/1/3/404/789104
- Z. Naturforsch 2002: http://www.znaturforsch.com/aa/v57a/s57a0812.pdf
- future4200.com: https://future4200.com/uploads/short-url/fpLQlboEBjM7ANtXZSD5emCBO7ANtXZSD5emCBO7AN.pdf

---

### 경로 3: 메틸 살리실산염 → 가수분해 → 살리실산 → 아세틸화
# ※ Solar Pro 4 추론 + 문헌 부분 참조 — SynthEx 결과 아님

반응식 (Solar Pro 4 추론, 문헌 부분 확인):
o-HO-C6H4-COOCH3 (메틸 살리실산염) + NaOH/H2O (가수분해)
  → 나트륨 살리실레이트 + CH3OH (메탄올)
  → (H2SO4 산 처리) → o-HO-C6H4-COOH (살리실산)
  → (경로 1의 아세틸화) → 아스피린

조건 (출처 있는 항목만. 출처 없는 항목 = 미확보):
- 가수분해 시약: NaOH 수용액 (출처: 일반 화학 지식 — 확인 가능한 문헌 URL 미확보 → 해당 항목 미확보)
- 가수분해 온도: 미확보
- 산 처리: H2SO4 (출처: 경로 1에서 확인된 H2SO4 사용 문헌)
- 이후: 경로 1과 동일한 아세틸화 단계

참고: 메틸 살리실산염(methyl salicylate)은 "겨울철 윤활제 오일(wintergreen oil)"로도 알려짐.
"Aspirin"의 "spir"이 Spiraea ulmaria(메도우스위트)에서 유래하며, 이 식물에도 살리실산 계열 화합물이 존재함.
경로 3은 이 역사적 연결 외 실용적 이점은 낮음.

출처: 메틸 살리실산염 일반 정보 — Wikipedia (아스피린 문서 내 참조), ChemTalk 등.

---

## 5. 실패 기록

### 실패 1: SynthEx 실행 방법 미확인 (유형 A — 설정 오류)

실패 유형: A: 설정 오류 (실행환경 — SynthEx 실행 명령·미확인)
실패 설명: SynthEx를 Solar Pro 4에서 실행하는 방법(어댑터·설정·실행 명령)을 확인하지 못함
중단 단계: Step 2 — SynthEx 공개 정보 확인
원문 상태: "제공된 Solar 어댑터·설정·실행 명령을 확인하지 못함"
근거 파일: https://github.com/schwallergroup/synthex (README 원문 확인)
조치: SynthEx 경로 탐색 미수행으로 기록. Step 2 이하에서 SynthEx 실행 생략.
       이후 경로는 모두 문헌 출처 기반 또는 Solar Pro 4 추론으로만 진행.

### 실패 2: (없음)

이 실행에서 유형 B(경로 탐색 실패)는 발생하지 않음.
- 분자 식별: 명칭·CAS·SMILES 모두 확인됨
- 문헌 검색: 2개 쿼리에서 15+ 출처 확보
- Solar Pro 4 경로 정보: 제공됨

---

## 6. 분석 (Solar Pro 4 추론 — SynthEx 결과 아님)

### 경로 비교 (출처 있는 정보 + Solar Pro 4 추론만)

| 항목 | 경로 1 | 경로 2 | 경로 3 |
|---|---|---|---|
| 단계 수 | 1단계 | 2단계 | 3단계 |
| 출처 있는 수율 범위 | 미확보 (출처별 상이, 단일 수치 없음) | 콜베-슈미트: 조건에 따라 11-99% 범위 (단일 수치 없음) | 미확보 |
| 전구체 입수 | 살리실산·아세트산 무수물 모두 상업용 (출처: 일반 지식) | 페놀·CO2 상업형, 고압 반응기 필요 | 메틸 살리실산염 상업형 |
| 안전성 | 강산·아세트산 무수물 주의 (문헌 전반 경고) | 고압 반응기 (80-100 atm) 필요 | 낮음 (NaOH 수용액) |
| 정제 용이성 | 재결정 + FeCl3 확인 (출처: 여러 매뉴얼) | 결정화 가능 (출처: 일반 지식) | 보통 |
| SynthEx 결과 여부 | 아님 — 문헌 + Solar Pro 4 추론 | 아님 — 문헌 + Solar Pro 4 추론 | 아님 — Solar Pro 4 추론 |

### 추천 (Solar Pro 4 추론 — SynthEx 결과 아님)

문헌 출처가 가장 풍부하고 단계가 가장 적은 경로 1을 우선 검토할 경로로 추천.

주의: 수율·온도·시간 등 구체적 수치는 출처마다 범위가 다르며 단일 수치가 없어
이 보고서에서는 "미확보"로 표시함. 특정 수치를 보편적 값으로 쓰지 않음.

---

## 7. 출처 목록

### 경로 1 출처
- UCSC CHEM 8M PDF: https://bpb-us-e1.wpmucdn.com/sites.ucsc.edu/dist/9/291/files/2023/04/Experiment-5-Synthesis-of-Aspirin.pdf
- Montpellier Vogel: https://tice.ac-montpellier.fr/ABCDORGA/Famille/Tp/ENGaspir.html
- STUBA: https://www.fchpt.stuba.sk/dokumenty/docs/ualch/ChemIQSoc/Organicka_a_farmaceuticka_chemia/EN/Preparation_of_acetylsalicylic_acid.pdf
- Chem21Labs (UofC): https://www2.chem21labs.com/labfiles/uofc_glaspirin_lab.pdf
- Wardisiani: https://wardisiani.com/Documents/Labs/lab36synthesisofaspirin.pdf
- Columbia C2507: https://www.columbia.edu/itc/chemistry/chem-c2507/navbar/aspirin.pdf
- LibreTexts: https://chem.libretexts.org/Ancillary_Materials/Laboratory_Experiments/Wet_Lab_Experiments/Organic_Chemistry_Labs/Experiments/1:_Synthesis_of_Aspirin_(Experiment)

### 경로 2 출처
- Wikipedia Kolbe-Schmitt: https://en.wikipedia.org/wiki/Kolbe%E2%80%93Schmitt_reaction
- PMC 2024: https://pmc.ncbi.nlm.nih.gov/articles/PMC11640782/
- RSC Sustainability 2023: https://pubs.rsc.org/su/article/1/3/404/789104
- Z. Naturforsch 2002: http://www.znaturforsch.com/aa/v57a/s57a0812.pdf
- future4200.com: https://future4200.com/uploads/short-url/fpLQlboEBjM7ANtXZSD5emCBO7ANtXZSD5emCBO7AN.pdf

### SynthEx 관련 출처
- GitHub: https://github.com/schwallergroup/synthex
- 논문: https://arxiv.org/abs/2608.07454
- SynthAtlas: https://synthatlas.epfl.ch

---

## 8. 결과 파일

보고서 (md): 20261118-aspirin-v2-782-pathway-analysis.md
로그 (log): 20261118-aspirin-v2-782-pathway-analysis.log
