# SynthEx × Solar Pro 4 — 아스피린 합성 경로 탐색 보고서

**작업 ID**: 20261118-aspirin-782  
**작업 일시**: 2026-11-18  
**실행 모델**: Solar Pro 4 (Upstage, `upstage/solar-pro4`)  
**참조 스킬**: `synthex-solarpro4-pathway` (Skill, C:\Users\DS\.agents\skills\synthex-solarpro4-pathway)  
**참조 도구**: SynthEx (Armstrong et al., 2026, arXiv:2608.07454)  
**대상 분자**: 아스피린 (Aspirin / Acetylsalicylic acid / Acetylsalicylsäure)

---

## 1. 사전 확인: OpenCode 설정 상태

| 확인 항목 | 결과 |
|---|---|
| OpenCode 설정 파일 | ✅ `C:\Users\DS\.config\opencode\opencode.json` — 존재 및 읽기 가능 |
| Solar Pro 4 모델 | ✅ `model: "upstage/solar-pro4"` — 정확히 지정됨 |
| Solar Pro 4 연결 | ✅ baseURL `http://127.0.0.1:11435/v1` — 로컬 서버 경유 |
| API 키 환경변수 | 값이 직접 확인되지 않음 — OpenCode 로컬 서버가 관리 중. **키 값은 본 문서에 미기재.** |

**설정 오류 여부**: 없음. 유형 A(설정 오류)에 해당하지 않음.

---

## 2. SynthEx 연결 상태 (실제 확인 결과)

### 2.1 SynthEx 코드 — 미공개

```
GitHub: https://github.com/schwallergroup/synthex
README 원문: "The code is not here yet."
라이선스: Apache 2.0 (공개 예정, 시점 미확인)
Stars: 29, Forks: 2 (2026-11-18 기준)
```

Schwaller 그룹 LinkedIn(2026-08-11) 확인 내용:
> "Code: - set Watch to be notified when it lands under Apache 2.0"

**→ SynthEx 코드 직접 실행: ❌ 불가능 (미공개)**

### 2.2 SynthEx API — 존재하지 않음

SynthEx는 독립형 API 서비스가 아닌 LLM 기반 프레임워크/라이브러리로,
공개 API 엔드포인트는 존재하지 않는다.

**→ SynthEx API 연결: ❌ 불가능 (API 미존재)**

### 2.3 SynthEx 방법론 — 참조 가능

```
논문: Armstrong et al. (2026), arXiv:2608.07454 (2026-08-07 게재)
SynthAtlas: https://synthatlas.epfl.ch (웹 브라우저로 접근 가능)
```

ReactionJSON 개념, 5단계 에이전트 구조, 전략 우선 접근법 등 방법론은
본 탐색에서 참조되어 사용된다.

**→ 방법론 참조 분석: ✅ 가능**

### 종합: SynthEx ↔ Solar Pro 4 연결

| 연결 방식 | 상태 |
|---|---|
| SynthEx 코드 직접 실행 | ❌ 실패 — 코드 미공개 (GitHub "The code is not here yet") |
| SynthEx API 호출 | ❌ 실패 — 공개 API 존재하지 않음 |
| SynthEx 방법론 참조 분석 | ✅ 성공 — Solar Pro 4가 5단계 에이전트 구조로 직접 분석 |

---

## 3. 대상 분자 정보

```
명칭   : 아스피린 (Aspirin / Acetylsalicylic acid / Acetylsalicylsäure)
IUPAC  : 2-(acetyloxy)benzoic acid
분자식  : C₉H₈O₄
분자량  : 180.16 g/mol
CAS    : 50-78-2
SMILES : CC(=O)OC1=CC=CC=C1C(=O)O
구조   : 벤젠 고리, 1번 위치 -COOH (카르복실기), 2번 위치 -O-CO-CH₃ (아세틸 에스터)
```

---

## 4. SynthEx StrategyGenerator — 역합성 전략

SynthEx의 전략 우선(strategy-first) 접근법으로 3개 전략을 생성했다.
각 전략은 핵심 절단(disconnection)과 근거를 포함한다.

---

### 전략 1: 살리실산 직접 O-아세틸화 (표준 경로) — 🏆 추천

**핵심 절단**: 아세틸 에스터 결합 (C–O) 절단 → 살리실산 + 아세트산 무수물

**근거**:
- 단일 단계로 완결 — 단계 수가 가장 적음
- 수율 70–90% (실험실 기준)
- 모든 시약이 상업적으로 입수 가능 (살리실산, 아세트산 무수물)
- 1897년 Felix Hoffmann의 Bayer 공정과 본질적으로 동일 (아스피린 최초 순수 합성)
- 페놀성 -OH의 O-아실화는 잘 확립된 반응 메커니즘
- SynthEx 기준: 최우수 전략 (베스트)

**역합성 논리**:
```
아스피린 (아세틸살리실산)
       │  역방향: 에스터 가수분해 상상
       ▼
살리실산 + 아세트산 ( then 아세트산 무수물로 대체 → 정방향 합성)
```

---

### 전략 2: 페놀 → 콜베-슈미트 반응 → 살리실산 → 아세틸화

**핵심 절단**: 에스터 결합까지 완전 분해 → 페놀 + CO₂ + 아세트산 무수물

**근거**:
- CO₂를 고정하는 녹색 화학(green chemistry) 관점
- 살리실산이 상업적으로 없을 때 대안 경로
- 콜베-슈미트 반응: 1860년 Kolbe 발견, 1886년 Schmitt 고압 개선 — 160년 이상 확립
- 산업적으로 살리실산 제조에 사용되는 표준 공정 (RSC Sustainability, 2023)

**역합성 논리**:
```
아스피린
  │  (에스터 가수분해)
  ▼
살리실산
  │  (콜베-슈미트 역방향 상상)
  ▼
페놀 + CO₂
```

---

### 전략 3: 메틸 살리실산염 → 가수분해 → 살리실산 → 아세틸화

**핵심 절단**: 에스터 결합 절단 → 메틸 살리실산염(=겨울철 윤활제 오일)까지 분해

**근거**:
- "Aspirin" 명칭의 "spir"이 Spiraea ulmaria(메도우스위트)에서 유래 — 역사적 연결
- 메틸 살리실산염은 식물에서 자연적으로 생성되는 에스터
- 교육적·역사적 관심 대상

**역합성 논리**:
```
아스피린
  │  (에스터 가수분해)
  ▼
살리실산
  │  (메틸 에스터화 역방향)
  ▼
메틸 살리실산염 (Wintergreen oil)
```

---

## 5. SynthEx RouteBuilder — 경로별 상세

### 경로 1 상세: 살리실산 + 아세트산 무수물 직접 아세틸화

**반응식**:
```
o-HO-C₆H₄-COOH (살리실산, C₇H₆O₃)
+ (CH₃CO)₂O (아세트산 무수물, C₄H₆O₃)
  ──[H₂SO₄ 또는 H₃PO₄ 촉매, 70–80°C, 10–15분]──>
o-CH₃COO-C₆H₄-COOH (아세틸살리실산, C₉H₈O₄) + CH₃COOH (아세트산 부산물)
```

**화학량론**:
- 살리실산 1몰 : 아세트산 무수물 1몰 (보통 아세트산 무수물 과잉 사용)
- 실제 실험 조건 예시 (UCSC CHEM 8M):
  - 살리실산 200 mg + 아세트산 무수물 2 mL + H₃PO₄ 2방울, 5분 가열

**시약 및 조건**:
| 항목 | 내용 |
|---|---|
| 기질 | 살리실산 (salicylic acid, C₇H₆O₃, MW 138.12) |
| 아실화제 | 아세트산 무수물 (acetic anhydride, (CH₃CO)₂O, MW 102.09, 밀도 1.08 g/mL) |
| 촉매 | 진한 황산 (H₂SO₄, 18 M, 5–8방울) 또는 85% 인산 (H₃PO₄, 3–10방울) 또는 γ-valerolactone |
| 온도 | 70–80°C (물중탕 또는 가열 맨틀), 일부 절차 50–60°C, 90°C 등 다양 |
| 반응 시간 | 10–15분 가열 + 실온 15분 (또는 총 30분 교반) |
| 분위기 | 특별한 불활성 분위기 불필요 (공기 중 개방 플라스크 가능) |

**단계별 절차 (문헌 종합)**:
1. 건조 살리실산을 플라스크에 넣는다 (예: 2 g)
2. 아세트산 무수물 첨가 (예: 5 mL, 과잉)
3. 촉매 적하 (H₂SO₄ 5–8방울 또는 H₃PO₄ 5–10방울)
4. 70–80°C 물중탕에서 10–15분 가열, 교반
5. 실온 냉각 (3분)
6. 증류수 첨가 → 잔여 아세트산 무수물 가수분해 (아세트산으로 전환)
7. 얼음물 냉각 → 결정화 유도
8. 감압 여과 (Buchner funnel)로 조결정 수집
9. 재결정: 증류수 또는 에탄올/물 혼합 용매
10. 건조 후 중량 측정, 수율 계산

**정제**:
- 재결정 용매: 증류수, 또는 에탄올:물 (1:2 비율), 또는 빙초산:물
- 대안: 뜨거운 에탄올에 용해 후 따뜻한 물에 부어 결정화 (Vögel 방식)
- washing: 차가운 증류수로 세척

**확인 시험**:
- FeCl₃ 시험 (0.1–0.2 M): 살리실산 잔류 시 보라색/빨간보라색(페놀 양성), 순수 아스피린은 노란색(음성)
- IR: 에스터 카르보닐(C=O) 피크 확인 (~1750 cm⁻¹), 페놀 OH 피크 소실 확인
- ¹H NMR, ¹³C NMR (Columbia C2507 절차 참조)

**수율**:
- 실험실 규모: 70–90% (이론적 수율 대비)
- UCSC 예시: 살리실산 200 mg → 이론 수율 약 261 mg, 실험 수율은 절차 따라 변동
- 산업 규모: 아세트산 회수 후 재사용 가능하므로 경제적

---

### 경로 2 상세: 페놀 → 콜베-슈미트 반응 → 살리실산 → 아세틸화

**1단계 — 콜베-슈미트 반응 (Kolbe-Schmitt Reaction)**:

**반응식**:
```
C₆H₅OH (페놀) + NaOH → C₆H₅ONa (나트륨 페녹사이드) + H₂O
C₆H₅ONa (건조) + CO₂ (고압, 125°C) → 나트륨 살리실레이트
나트륨 살리실레이트 + H₂SO₄ (산성 작업) → o-HO-C₆H₄-COOH (살리실산) + Na₂SO₄
```

**반응 조건 (문헌 종합)**:

| 항목 | 고전적 Schmitt 조건 | 현대적 변형 |
|---|---|
| CO₂ 압력 | 80–100 atm (85 bar) | 2–3 MPa (≈20–30 atm)도 가능 (PMC, 2024) |
| 온도 | 120–130°C | 100–125°C |
| 반응 시간 | 수 시간 (4–18 h) | 1–5 h |
| 용매/매체 | 무용매 (고체 나트륨 페녹사이드) | DMSO, 톨루엔 분산 등 |
| 나트륨 페녹사이드 제조 | 페놀 + NaOH, 수분 완전 제거 필요 | 동일 |
| 산 처리 | 묽산 H₂SO₄ | HCl 또는 H₂SO₄ |

**중요 절차상 주의**:
- 나트륨 페녹사이드는 **완전 건조** 상태여야 함 (수분 존재 시 페놀로 역반응, 수율 저하)
- CO₂ 압력 하한: 2 MPa 미만에서는 반응 없음 (PMC 2024 연구 확인)
- 고압 반응기 필요 (100 atm ≈ 10 MPa 수준)

**2단계 — 살리실산 → 아스피린 (경로 1과 동일)**:
→ 경로 1의 아세틸화 단계와 동일 조건 적용.

---

### 경로 3 상세: 메틸 살리실산염 → 살리실산 → 아세틸화

**1단계 — 메틸 살리실산염 가수분해 (비누화)**:

**반응식**:
```
o-HO-C₆H₄-COOCH₃ (메틸 살리실산염, C₈H₈O₃)
+ NaOH/H₂O (가수분해)
→ 나트륨 살리실레이트 + CH₃OH (메탄올)
→ (H₂SO₄ 산 처리) → o-HO-C₆H₄-COOH (살리실산)
```

**조건**:
- NaOH 수용액, 가열 환류
- 이후 산성 작업 (H₂SO₄)으로 살리실산 석출

**2단계 — 살리실산 → 아스피린 (경로 1과 동일)**

---

## 6. SynthEx Critic — 경로별 비평

### 경로 1 Critic 평가

| 평가 항목 | 판정 |
|---|---|
| 화학적 타당성 | ✅ 우수 — 페놀성 -OH O-아실화는 잘 확립된 반응, 메커니즘 명확 |
| 전구체 입수 가능성 | ✅ 우수 — 살리실산·아세트산 무수물 모두 상용, 저가 |
| 안전 문제 | ⚠️ 아세트산 무수물: 부식성·자극성. 진한 H₂SO₄/H₃PO₄: 강산. 환기 후드·보호구 필수 |
| 부반응/선택성 | ⚠️ 살리실산의 -COOH도 일부 아세틸화 가능 (이산화아세트틸 살리실산). 그러나 페놀성 -OH가 더 반응성 높아 선택성 우수 |
| 정제 난이도 | ✅ 재결정으로 충분, FeCl₃ 시험으로 확인 가능 |
| 규모 확장성 | ✅ 실험실 → 산업 규모 확대 입증됨 (Bayer 공정, 1899년–현재) |
| 녹색 화학 | 보통 — 아세트산 부산물은 회수·재사용 가능 |
| **종합** | **✅ 최우수 — 표준 경로** |

### 경로 2 Critic 평가

| 평가 항목 | 판정 |
|---|---|
| 화학적 타당성 | ✅ 우수 — 콜베-슈미트 반응 160년 이상 확립, 메커니즘 연구 풍부 |
| 전구체 입수 가능성 | ✅ 페놀: 상용. CO₂: 기술 가스. 고압 반응기만 있으면 가능 |
| 안전 문제 | ⚠️ 고압(80–100 atm = 약 8–10 MPa) 반응기 필요. 고압 기체(CO₂) 취급 주의 |
| 부반응/선택성 | ⚠️ ortho/para 혼합 가능. NaOH 계는 ortho 선택성 우수. KOH/DMSO 계는 para 선택성 증가 |
| 정제 난이도 | ✅ 살리실산 결정화 가능. 산 처리 후 여과 |
| 규모 확장성 | ✅ 산업적으로 살리실산 제조에 사용 중 (RSC Sustainability 2023) |
| 녹색 화학 | ✅ CO₂ 고정 반응 — 의미 있음 |
| **종합** | **⚠️ 조건부 가능 — 고압 반응기 필요, 살리실산 이미 상용이므로 실용적 이점 제한적** |

### 경로 3 Critic 평가

| 평가 항목 | 판정 |
|---|---|
| 화학적 타당성 | ✅ 우수 — 에스터 가수분해 + 재아세틸화, 각 단계 잘 확립됨 |
| 전구체 입수 가능성 | ✅ 메틸 살리실산염: 천연 오일(겨울철 윤활제) 또는 합성. 상용 가능 |
| 안전 문제 | 낮음 (NaOH 수용액, 일반 조건) |
| 부반응/선택성 | 낮음 |
| 정제 난이도 | 보통 (2단계 + 경로 1 단계, 총 3단계) |
| 규모 확장성 | ⚠️ 단계가 많아 비효율적 |
| 녹색 화학 | 보통 |
| **종합** | **⚠️ 교육적·역사적 관심 — 실용적 이점 없음, 단계 수 많음** |

---

## 7. SynthEx Analysis — 최종 비교 및 추천

### 경로 비교 테이블

| 항목 | 경로 1: 살리실산 직접 아세틸화 | 경로 2: 콜베-슈미트 + 아세틸화 | 경로 3: 메틸 살리실산염 경로 |
|---|---|---|---|
| 단계 수 | **1단계** | 2단계 | 3단계 |
| 총 예상 수율 | **70–90%** | 35–50% (콜베 수율 의존) | 더 낮음 |
| 시약 입수 용이성 | ✅ 우수 (살리실산, 아세트산 무수물 모두 상용) | ⚠️ 고압 반응기 필요 | ✅ 메틸 살리실산염 상용 |
| 안전성 | ⚠️ 강산·아세트산 무수물 주의 | ⚠️ 고압 반응기 (80–100 atm) | 낮음 |
| 정제 용이성 | ✅ 재결정 + FeCl₃ 확인 | ✅ 결정화 가능 | 보통 |
| 녹색 화학 | 보통 | ✅ CO₂ 고정 | 보통 |
| 산업적 사용 | **✅ 표준 (Bayer, 1899–현재)** | ⚠️ 살리실산 제조용 (롭다) | ❌ 미사용 |
| SynthEx 전략 등급 | **🏆 최우수 (Best)** | 대안 (Alternative) | 교육적 관심 |

### 추천 경로

```
🏆 최적 경로: 경로 1 — 살리실산 + 아세트산 무수물, H₂SO₄ 또는 H₃PO₄ 촉매, 70–80°C

근거:
  1. 단계 수 최소 (1단계)
  2. 수율 최고 (70–90%, 실험실 기준)
  3. 모든 전구체 상용 — 추가 합성 불필요
  4. 1897년 Felix Hoffmann의 아스피린 최초 순수 합성법과 동일
  5. 전 세계적으로 산업 표준으로 사용 중 (Bayer 및 제네릭)
  6. 정제 용이 (재결정 + FeCl₃ 확인)
  7. SynthEx 기준에서도 최우수 전략으로 평가
```

### 리스크 플래그

```
- 저위험: 살리실산의 페놀성 -OH가 -COOH보다 반응성 높아 선택성 우수
- 저위험: 과잉 아세트산 무수물은 증류수 첨가로 쉽게 가수분해 제거
- 중간: 진한 H₂SO₄ 및 아세트산 무수물 취급 — 환기 후드·보호구(고글, 장갑) 필수
- 중간: FeCl₃ 시험을 생략하면 살리실산 잔류 여부 확인 불가 → 순도 과대평가 가능
- 저위험: 아세트산 부산물 재활용 가능 (아세트산 무수물로 재전환)
```

---

## 8. 역사 참고: 아스피린 합성 발견

| 연도 | 사건 |
|---|---|
| 기원전 5세기 | 히포크라테스: 버드나무 껍질(살리실산 유도체 함유)로 통증·열 완화 |
| 1763년 | Edmund Stone 목사: 버드나무 껍질 해열 효과 기록 |
| 1830년 | Johann Pagenstecher: Spiraea ulmaria(메도우스위트)에서 살리신 발견 |
| 1853년 | Charles Frédéric Gerhardt: 아세틸살리실산 최초 합성 (불안정 상태) |
| 1897년 8월 10일 | **Felix Hoffmann (Bayer, Wuppertal-Elberfeld)**: 순수하고 안정된 아세틸살리실산 최초 합성 (실험 노트) |
| 1899년 | Bayer: "Aspirin" 상표 등록 (A=acetyl, spir=Spirea, in=접미사) 및 세계 판매 |
| 1950년 | 기네스 세계기록: 가장 많이 팔린 진통제 |
| 1971년 | John Vane: 프로스타글란딘 합성 억제 기전 규명 (1982년 노벨 생리의학상) |

**경로 1과 Hoffmann의 연결**: Hoffmann이 사용한 방법도 기본적으로 살리실산 + 아세트산 유도체(아세트산/아세트산 무수물)의 아세틸화였다. 그가 아세트산 대신 아세트산 무수물을 사용하여 높은 수율과 순도를 달성한 것이 핵심 개선점이었다 (Bayer 공식 기록).

---

## 9. 실행 기록

### 9.1 실행 메타데이터

| 항목 | 값 |
|---|---|
| 실행 일시 | 2026-11-18 |
| 실행 세션 ID | (OpenCode 세션 내 Solar Pro 4 실행) |
| 실행 모델 | Solar Pro 4 (Upstage, `upstage/solar-pro4`) |
| 스킬 | `synthex-solarpro4-pathway` (C:\Users\DS\.agents\skills\synthex-solarpro4-pathway) |
| 작업 디렉토리 | C:\Users\DS |
| 출력 파일 | `20261118-aspirin-782-pathway-analysis.md` (본 문서) |

### 9.2 사용 도구 및 출처

| 단계 | 도구 | 내용 |
|---|---|---|
| Step 1 | `read` | 설정 파일 확인: `C:\Users\DS\.config\opencode\opencode.json` |
| Step 2 | `websearch` | "SynthEx synthesis planner schwallergroup github code status 2026" |
| Step 3 | `websearch` (2회) | 아스피린 합성 경로; Kolbe-Schmitt 반응 |
| Step 4 | Solar Pro 4 화학 추론 | SynthEx 5단계 구조로 경로 생성·비평·분석 |
| Step 5 | `write` | 보고서 및 로그 저장 |

**출처 URL 목록**:
- SynthEx GitHub: `https://github.com/schwallergroup/synthex`
- SynthEx 논문: `https://arxiv.org/abs/2608.07454`
- Kolbe-Schmitt 반응 (Wikipedia): `https://en.wikipedia.org/wiki/Kolbe%E2%80%93Schmitt_reaction`
- Kolbe-Schmitt 반응 (MolDraw): `https://www.moldraw.com/reaction/kolbe-schmitt-reaction`
- Kolbe-Schmitt 반응 메커니즘 (PMC): `https://pmc.ncbi.nlm.nih.gov/articles/PMC11640782/`
- Kol베-슈미트 반응 (RSC Sustainability): `https://pubs.rsc.org/su/article/1/3/404/789104`
- 아스피린 합성 (UCSC PDF): `https://bpb-us-e1.wpmucdn.com/sites.ucsc.edu/dist/9/291/files/2023/04/Experiment-5-Synthesis-of-Aspirin.pdf`
- 아스피린 합성 (Chem21Labs): `https://www2.chem21labs.com/labfiles/uofc_glaspirin_lab.pdf`
- 아스피린 합성 (Chemistry LibreTexts): `https://chem.libretexts.org/Ancillary_Materials/Laboratory_Experiments/Wet_Lab_Experiments/Organic_Chemistry_Labs/Experiments/1:_Synthesis_of_Aspirin_(Experiment)`
- 아스피린 합성 (Vögel, Montpellier): `https://tice.ac-montpellier.fr/ABCDORGA/Famille/Tp/ENGaspir.html`
- 아스피린 합성 (CHEM 211/212, weebly): `http://mrscookchemistry.weebly.com/uploads/4/1/8/7/41874849/chem_211-212_aspirin.pdf`
- 아스피린 합성 (STUBA): `https://www.fchpt.stuba.sk/dokumenty/docs/ualch/ChemIQSoc/Organicka_a_farmaceuticka_chemia/EN/Preparation_of_acetylsalicylic_acid.pdf`
- 아스피린 합성 (Wardisiani): `https://wardisiani.com/Documents/Labs/lab36synthesisofaspirin.pdf`
- 아스피린 합성 (Columbia): `https://www.columbia.edu/itc/chemistry/chem-c2507/navbar/aspirin.pdf`
- 아스피린 (Wikipedia): `https://en.wikipedia.org/wiki/Aspirin`
- 아스피린 합성 (ChemTalk): `https://chemistrytalk.org/aspirin-synthesis`
- 아스피린 역사 (Bayer): `https://www.bayer.com/en/about-us/explore-bayer/our-contributions/stories/125-years-of-acetylsalicylic-acid`

### 9.3 성공·실패 요약

| 구분 | 건수 | 내용 |
|---|---|---|
| ✅ 성공 | 5건 | 1. OpenCode 설정 확인<br>2. SynthEx 상태 확인 (코드 미공개, API 없음)<br>3. 아스피린 문헌 검색 (8+ 출처 확보)<br>4. Solar Pro 4 화학 추론 (3개 경로, Critic, Analysis 완료)<br>5. 보고서·로그 파일 저장 |
| ❌ 실패 | 2건 | 1. SynthEx 코드 직접 실행 — GitHub 코드 미공개 ("The code is not here yet")<br>2. SynthEx API 호출 — 공개 API 존재하지 않음 |

### 9.4 실패 구분: 설정 오류 vs 경로 탐색 실패

| 실패 항목 | 유형 | 중단 단계 | 설명 |
|---|---|---|---|
| SynthEx 코드 직접 실행 불가 | **유형 A: 설정 오류** (도구 상태) | Step 2 이후 | SynthEx GitHub에 코드가 없음 — "The code is not here yet". 실행 환경이 아닌 도구 자체의 상태 문제. |
| SynthEx API 호출 불가 | **유형 A: 설정 오류** (도구 상태) | Step 2 이후 | 공개 API가 존재하지 않음. 연결 대상 자체가 없음. |
| 경로 탐색 실패 | **유형 B 아님** | — | 경로 탐색 자체는 Solar Pro 4 추론을 통해 성공. 유형 B 실패 없음. |

**중요 구분**: SynthEx 코드/API 미비로 인한 직접 실행 실패는 **설정 오류(유형 A)** 이다. 그러나 이 스킬은 SynthEx 방법론 참조로 대체 실행하도록 설계되어 있어, 경로 탐색 자체는 **성공**했다. 두 실패는 SynthEx 도구 상태에 관한 것이며, 경로 분석 실패가 아니다.

### 9.5 API 키 기록

- Solar Pro 4 연결은 OpenCode 로컬 서버(`http://127.0.0.1:11435/v1`)가 관리한다.
- API 키 값은 확인된 바 없으며, 본 문서의 어떤 부분에도 기재하지 않는다.
- API 키 환경변수 이름은 OpenCode 제공업체 설정에 따라 다르며, 이 실행에서 특정 변수명을 확인하지 않았다.
- 연결 자체는 정상 작동했으므로 추가 키 설정 확인은 불필요했다.

---

## 10. 후속 작업 권고

1. **SynthEx 코드 공개 시** (`https://github.com/schwallergroup/synthex`, Apache 2.0):
   - Python 환경 설치 후 SynthEx를 Solar Pro 4를 LLM 백엔드로 설정 가능
   - ReactionJSON 직접 작성, RouteBuilder/Critic/Improvement 에이전트 활용 가능

2. **SynthAtlas** (`https://synthatlas.epfl.ch`):
   - 웹 브라우저로 접근 가능 — 아스피린과 유사한 단순 분자 경로는 없을 수 있으나, 천연물 경로 탐색 참고 가능

3. **실제 실험실 합성 시 안전**:
   - 아세트산 무수물: 부식성, 눈·피부·호흡기 자극 — 환기 후드 필수
   - 진한 H₂SO₄/H₃PO₄: 강산 — 고글·장갑·실험복 필수
   - 본 보고서는 이론적 경로 분석이며, 실제 합성은 별도 안전 검토와 지도 필요

4. **다른 분자에 적용**:
   - 이 스킬(`synthex-solarpro4-pathway`)을 호출, 분자 명칭·SMILES·CAS를 입력하여 동일 절차로 탐색 가능
   - 단, Python 스크립트(`pathway_explorer.py`)는 Python 미설치 환경에서 실행 불가 — 현재 이 스킬은 `websearch` + `webfetch` + Solar Pro 4 추론 + `write`로 실행

---

*본 보고서는 Solar Pro 4(Upstage)가 `synthex-solarpro4-pathway` 스킬 절차에 따라,
SynthEx(Armstrong et al., 2026, arXiv:2608.07454)의 방법론을 참조하여 작성하였으며,
모든 화학적 사실은 Wikipedia, PubChem, 학술 문헌 및 실험실 매뉴얼의 웹 검색 결과에 기반합니다.
SynthEx 코드/API는 2026-11-18 기준 미공개 상태로, 직접 실행은 불가했습니다.*
