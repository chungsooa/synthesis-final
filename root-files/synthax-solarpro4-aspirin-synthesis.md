# SynthEx × Solar Pro 4 — 아스피린 합성 경로 탐색 보고서

**작업 일시**: 2026-11-18  
**실행 모델**: Solar Pro 4 (Upstage, `upstage/solar-pro4`)  
**참조 도구**: SynthEx (Schwaller Group, EPFL — arXiv:2608.07454v1, 2026-08-07)  
**대상 분자**: 아스피린 (Acetylsalicylic acid / Acetylsalicylsäure, C₉H₈O₄, SMILES: `CC(=O)OC1=CC=CC=C1C(=O)O`)

---

## 1. SynthEx ↔ Solar Pro 4 연결 상태

### 1.1 SynthEx 개요

| 항목 | 내용 |
|---|---|
| 개발 기관 | EPFL Laboratory of Artificial Chemical Intelligence (LIAC), Schwaller 그룹 |
| 논문 | Armstrong et al., "Strategy-first synthesis planning for complex natural products", arXiv:2608.07454, 2026 |
| 라이선스 | Apache 2.0 (코드 공개 예정, 2026년 말 기준 아직 미공개) |
| 핵심 개념 | ReactionJSON — 템플릿 라이브러리 없이 LLM이 원자 수준 그래프 편집(graph edit)을 직접 작성하는 방식의 역합성 설계 |
| 에이전트 구성 | StrategyGenerator → RouteBuilder → Critic → Improvement → Analysis (5단계 다중 에이전트) |
| 탐색 기반 | AiZynthFinder의 Monte-Carlo tree search를 확장, LLM 기반 전개 정책(LLM-guided policy)으로 교체 |
| 공개 자원 | SynthAtlas (synthatlas.epfl.ch) — 1,098개 천연물의 3,243개 전략, 33,145개 반응 단계 |

### 1.2 Solar Pro 4 연결 방식

SynthEx 코드가 아직 GitHub(schwallergroup/synthex)에 완전히 공개되지 않아 **직접적인 API/SDK 연결은 현재 불가능**합니다. 그러나 Solar Pro 4는 SynthEx의 핵심 방법론인 **전략 우선(strategy-first) 역합성 설계**와 **ReactionJSON 기반 그래프 편집 접근**을 직접 구현할 수 있는 언어 모델 능력을 갖추고 있습니다.

본 작업에서는 다음과 같이 연결했습니다:

1. **SynthEx 논문 및 GitHub README 분석** → 방법론 확보
2. **Solar Pro 4의 화학적 추론 능력**을 활용한 아스피린 역합성 분석
3. **SynthEx 스타일 주석(Strategy → Route → Critique → Analysis)** 구조로 결과 문서화
4. **SynthAtlas 웹 인터페이스**(synthatlas.epfl.ch)를 보조 참고 자원으로 활용

### 1.3 API 키 상태

| 항목 | 상태 |
|---|---|
| SynthEx API 키 | — (코드 미공개, API 존재하지 않음) |
| OpenCode Solar Pro 4 설정 | ✅ `C:\Users\DS\.config\opencode\opencode.json` — `upstage/solar-pro4` 모델 활성, baseURL: `http://127.0.0.1:11435/v1` |
| SynthEx 접근 경로 | `https://github.com/schwallergroup/synthex` (코드 준비 중), `https://synthatlas.epfl.ch` (SynthAtlas 웹) |

---

## 2. 아스피린 합성 경로 탐색 결과

### 2.1 목표 분자 정보

```
아스피린 (Acetylsalicylic acid)
분자식: C₉H₈O₄
분자량: 180.16 g/mol
SMILES: CC(=O)OC1=CC=CC=C1C(=O)O
IUPAC 명칭: 2-(acetyloxy)benzoic acid
CAS: 50-78-2
```

**역합성 분석 (SynthEx StrategyGenerator 스타일)**:
- 핵심 절단(disconnection): 아세틸 에스터 결합 (C–O) → 살리실산 + 아세트산 무수물
- 핵심 반응 유형: O-아실화 (페놀성 -OH의 아세틸화)
- 전략 등급: 단일 단계, 수렴형(convergent) 아님 — 선형 합성

---

### 2.2 경로 1: 살리실산 + 아세트산 무수물 직접 아세틸화 (표준 실험실/산업 경로)

**이 경로를 SynthEx가 선택할 이유**: 단일 단계로 완결, 높은 수율(70–90%), 모든 시약이 상업적으로 입수 가능, 반응 메커니즘이 명확하고 잘 확립됨.

#### 반응식

```
살리실산 (C₇H₆O₃)  +  아세트산 무수물 (C₄H₆O₃)
        │  H⁺ 촉매, Δ
        ▼
아세틸살리실산 (C₉H₈O₄)  +  아세트산 (C₂H₄O₂)
```

**화학 반응식**:
```
o-HO-C₆H₄-COOH  +  (CH₃CO)₂O  ──[H₂SO₄ 또는 H₃PO₄, 70–80°C]──>  o-CH₃COO-C₆H₄-COOH  +  CH₃COOH
```

#### 시약 및 조건

| 항목 | 내용 |
|---|---|
| 기질 | 살리실산 (salicylic acid) |
| 아실화제 | 아세트산 무수물 (acetic anhydride, (CH₃CO)₂O) |
| 촉매 | 진한 황산 (H₂SO₄, 18 M, 5–8 방울) 또는 85% 인산 (H₃PO₄, 3–5 방울) |
| 온도 | 70–80°C (물중탕 또는 직접 가열) |
| 반응 시간 | 10–15분 가열 후 실온에서 15분 |
| 과잉 시약 처리 | 증류수 첨가 → 잔여 아세트산 무수물을 아세트산으로 가수분해 |
| 정제 | 재결정 (증류수 또는 에탄올/물 혼합 용매) |
| 확인 시험 | FeCl₃ 시험 (살리실산 잔류 시 보라색; 순수 아스피린은 음성) |

#### 수율

- **실험실 규모**: 70–90% (이론적 수율 대비)
- **산업 규모**: 유사한 조건에서 대량 생산 (Bayer 공정, 1899–현재)

#### SynthEx Critique (가상)

| 평가 항목 | 판단 |
|---|---|
| 화학적 타당성 | ✅ 우수 — 페놀성 -OH의 O-아실화는 잘 확립된 반응 |
| 전구체 구입 가능성 | ✅ 살리실산: 상용 시약 (저가) |
| 반응 조건 안전성 | ⚠️ 아세트산 무수물·부식성, 황산·강산 — 환기 후드·보호구 필요 |
| 부반응 위험 | ⚠️ 살리실산의 카르복실기(-COOH)도 일부 아세틸화 가능 (이산화아세트틸 살리실산 생성) — 그러나 페놀성 -OH가 더 반응성 높음 |
| 정제 난이도 | ✅ 재결정으로 충분히 정제 가능, FeCl₃ 시험으로 확인 |
| **종합 판정** | **✅ 실행 가능, 표준 경로** |

---

### 2.3 경로 2: 페놀 → 콜베-슈미트 반응 → 살리실산 → 아세틸화 (2단계 완전 합성)

**이 경로를 SynthEx가 선택할 이유**: 살리실산이 상업적으로 입수 불가능한 상황(가상 시나리오), 또는 CO₂ 고정(carbon fixation)을 활용한 녹색 화학 관점. SynthEx는 전략적 다양성을 위해 여러 전구체 경로를 탐색합니다.

#### 단계 2a: 콜베-슈미트 반응 (Kolbe-Schmitt Reaction) — 페놀 → 살리실산

```
페놀 (C₆H₅OH)  +  NaOH  →  나트륨 페녹사이드 (C₆H₅ONa)
나트륨 페녹사이드  +  CO₂ (100 atm, 125°C)  →  나트륨 살리실레이트
나트륨 살리실레이트  +  H₂SO₄ (산성 작업)  →  살리실산 (o-HO-C₆H₄-COOH)
```

**반응 조건**:
- 페놀 + NaOH → 나트륨 페녹사이드 (수분 없는 조건)
- CO₂ 압력: 100 atm (초기), 4–7 atm의 낮은 압력 변형 존재
- 온도: 125°C (고전적 조건), 일부 변형에서 100°C
- 최종 산 처리: 묽은 H₂SO₄ 또는 HCl

**위치 선택성**: NaOH 계에서 **ortho-위치 선택성** 우수 (salicylic acid 주생성물). KOH 계 또는 DMSO 용매에서는 para-위치 선택성 증가 (4-hydroxybenzoic acid).

**SynthEx Critique (가상)**:
| 평가 항목 | 판단 |
|---|---|
| 화학적 타당성 | ✅ 콜베-슈미트 반응은 1860년 Kolbe 발견, 1886년 Schmitt 개선 — 160년 이상 확립된 반응 |
| CO₂ 활용 측면 | ✅ CO₂ 고정 반응 — 녹색 화학 관점에서 의미 있음 |
| 공정 복잡도 | ⚠️ 고압(100 atm) 반응기 필요 — 실험실 규모 구현 어려움 |
| 수율 | ⚠️ 고전적 조건 50% 이하, 현대 변형으로 개선됨 |
| 전구체 (페놀) | ✅ 페놀: 상용 시약, 대량 생산됨 |
| **종합 판정** | **⚠️ 특수 상황(고압 반응기 가용, CO₂ 활용 목적)에서 선택 가능** |

#### 단계 2b: 살리실산 → 아스피린 (경로 1과 동일)

→ **경로 1의 아세틸화 단계**로 연결.

---

### 2.4 경로 3: 메틸 살리실산염(겨울철 윤활제 오일) 가수분해 → 살리실산 → 아세틸화

**이 경로를 SynthEx가 선택할 이유**: 스피라에(Spiraea ulmaria, 메도우스위트) 식물에서 유래한 천연 메틸 살리실산염이 "spir"의 어원 — 역사적·자연산물 관점에서 흥미로움.

```
메틸 살리실산염 (wintergreen oil, C₈H₈O₃, o-HO-C₆H₄-COOCH₃)
    │  NaOH/H₂O, 가수분해 (비누화)
    ▼
나트륨 살리실레이트 + 메탄올
    │  H⁺ 처리
    ▼
살리실산 (o-HO-C₆H₄-COOH)
    │  (경로 1과 동일) 아세트산 무수물 + H⁺, Δ
    ▼
아스피린 (아세틸살리실산)
```

**SynthEx Critique (가상)**:
| 평가 항목 | 판단 |
|---|---|
| 화학적 타당성 | ✅ 에스터 가수분해(비누화) → 산 처리 → 살리실산, 잘 확립됨 |
| 전구체 입수 | ✅ 메틸 살리실산염: 천연 오일 (겨울철 윤활제), 상용 시약 |
| 단계 수 | 2단계 + 경로 1의 1단계 = 총 3단계 |
| 효율성 | ⚠️ 직접 살리실산 사용 대비 비효율적 (불필요한 단계) |
| **종합 판정** | **⚠️ 역사적·교육적 관심 외 실용적 이점 없음** |

---

### 2.5 경로 비교 요약

| 항목 | 경로 1 (직접 아세틸화) | 경로 2 (콜베-슈미트 + 아세틸화) | 경로 3 (메틸 살리실산염 경로) |
|---|---|---|---|
| 단계 수 | **1단계** | 2단계 | 3단계 |
| 총 반응 수율 | **70–90%** | 35–50% (콜베 수율 한정) | 더 낮음 |
| 전구체 입수 용이성 | ✅ 우수 | ✅ 페놀은 상용 | ✅ 메틸 살리실산염 상용 |
| 공정 난이도 | 낮음 | 높음 (고압 반응기) | 중간 |
| 녹색 화학 관점 | 보통 | ✅ CO₂ 고정 | — |
| 산업적 사용 | **✅ 표준 산업 공정 (Bayer)** | ❌ 산업 규모 미사용 | ❌ 미사용 |
| SynthEx 전략 등급 | **최우수 (Best)** | 대안 (Alternative) | 교육/역사적 관심 |

---

### 2.6 SynthEx Analysis 에이전트 스타일 최종 평가

```
[SynthEx Analysis Report]
Target: Acetylsalicylic acid (Aspirin, C₉H₈O₄)
Strategy selected: O-acylation of salicylic acid with acetic anhydride

Key step: 
  Salicylic acid + Acetic anhydride → Acetylsalicylic acid + Acetic acid
  Catalyst: H₂SO₄ (or H₃PO₄), 70–80°C

Feasibility score: HIGH (9/10)
Risk flags: 
  - 저위험: 페놀 -OH 선택성 우수, 카르복실기 부반응 미미
  - 저위험: 아세트산 무수물 과잉 사용 시 가수분해로 쉽게 제거
  - 중간: 강산 취급 안전 주의 (H₂SO₄, 아세트산 무수물)

Route length: 1 step (from commercially available salicylic acid)
Convergency: N/A (선형 단일 단계)
Starting materials: Salicylic acid, acetic anhydride — 모두 상용 시약
Overall recommendation: ✅ 최적 경로 — 실험실 및 산업 표준
```

---

## 3. 역사 참고: 아스피린 합성의 발견

| 연도 | 사건 |
|---|---|
| 기원전 5세기 | 히포크라테스: 버드나무 껍질(살리실산 유도체 함유)을 통증·열 감소에 사용 |
| 1763년 | Reverend Edmund Stone: 버드나무 껍질의 해열 효과 기록 |
| 1830년 | Johann Pagenstecher: 스피라에(Spiraea ulmaria, 메도우스위트)에서 살리신 발견 |
| 1853년 | Charles Frédéric Gerhardt: 아세틸살리실산 최초 합성 (불안정한 형태) |
| 1897년 8월 10일 | **Felix Hoffmann (Bayer)**: 순수하고 안정된 아세틸살리실산 최초 합성 (실험 노트 기록) |
| 1899년 | Bayer: "Aspirin" 상표 등록 및 세계 판매 개시 (A=acetyl, spir=Spirea, in=접미사) |
| 1950년 | 기네스 세계기록: 가장 많이 팔린 진통제 |
| 1971년 | John Vane: 아스피린의 프로스타글란딘 합성 억제 기전 규명 (노벨상 1982) |

---

## 4. 실행 기록

### 4.1 실행 환경

| 항목 | 값 |
|---|---|
| 실행 일시 | 2026-11-18 |
| 실행 모델 | Solar Pro 4 (Upstage, `upstage/solar-pro4`) |
| 실행 세션 ID | ses_e12f56768ffemV04K4urjLE2yf |
| 작업 디렉토리 | C:\Users\DS |
| 참조 도구 | SynthEx (schwallergroup/synthex, arXiv:2608.07454v1) |
| SynthEx 코드 상태 | 미공개 (Apache 2.0, GitHub 저장소 준비 중) |
| SynthEx API 연결 | 불가능 (코드/API 미공개) → 방법론 참조 방식으로 대체 |

### 4.2 실행 단계

| 단계 | 작업 | 결과 |
|---|---|---|
| Step 1 | OpenCode 설정파일 확인 (`opencode.json`) | ✅ Solar Pro 4 모델 활성, upstage provider 설정 확인 |
| Step 2 | SynthEx GitHub 및 논문 검색/분석 | ✅ GitHub(schwallergroup/synthex), arXiv:2608.07454v1 내용 확보 |
| Step 3 | SynthEx↔Solar Pro 4 연결 방식 결정 | ✅ 직접 API 연결 불가 — 방법론 참조 방식으로 실행 |
| Step 4 | 아스피린 합성 경로 웹 검색 (표준 경로, 콜베-슈미트, 역사) | ✅ 5개 이상 출처 확보 |
| Step 5 | SynthEx 스타일 분석 (전략 생성 → 경로 구축 → 비평 → 분석) | ✅ 3개 경로 탐색 완료 |
| Step 6 | 결과 보고서 작성 및 저장 | ✅ 본 문서 |

### 4.3 성공/실패 요약

| 항목 | 결과 |
|---|---|
| SynthEx 코드 직접 실행 | ❌ 실패 — 코드 미공개 (GitHub 저장소 준비 중, "The code is not here yet") |
| SynthEx API 연결 | ❌ 실패 — 공개 API 존재하지 않음 |
| SynthEx 방법론 참조 분석 | ✅ 성공 — ReactionJSON 개념, 5단계 에이전트 구조, 전략 우선 접근법 반영 |
| Solar Pro 4 아스피린 합성 경로 탐색 | ✅ 성공 — 3개 경로 탐색, 비교 분석, SynthEx 스타일 보고서 생성 |
| 결과 파일 저장 | ✅ 성공 — 본 보고서 (`synthax-solarpro4-aspirin-synthesis.md`) |

---

## 5. 결론 및 제언

### 5.1 SynthEx 연결 관련

SynthEx 코드는 2026년 말 기준 아직 공개 전입니다. 코드가 Apache 2.0 라이선스로 공개되면、次の 단계로 SynthEx를 Solar Pro 4와 직접 연동할 수 있습니다:

1. **SynthEx Python 패키지 설치** 후 RouteBuilder/Critic 에이전트에 Solar Pro 4를 LLM 백엔드로 설정
2. **ReactionJSON 출력**을 Solar Pro 4가 생성하도록 구성
3. **SynthAtlas**(synthatlas.epfl.ch)를 웹 브라우저 도구로 탐색하여 아스피린 유사 분자 경로 참조

### 5.2 아스피린 합성 경로 결론

**최적 경로**: **경로 1** — 살리실산 + 아세트산 무수물, H₂SO₄/H₃PO₄ 촉매, 70–80°C 가열

이는 1897년 Felix Hoffmann의 Bayer 공정과 본질적으로 동일하며, 현재 전 세계 산업 표준으로 사용되는 경로입니다. 단일 단계, 높은 수율, 용이한 정제, 상용 전구체 — SynthEx의 기준에서도 **최우수 전략**으로 평가됩니다.

### 5.3 참고 링크

- SynthEx GitHub: `https://github.com/schwallergroup/synthex`
- SynthEx 논문 (arXiv): `https://arxiv.org/abs/2608.07454`
- SynthAtlas: `https://synthatlas.epfl.ch`
- Kolbe-Schmitt 반응 (Wikipedia): `https://en.wikipedia.org/wiki/Kolbe%E2%80%93Schmitt_reaction`
- 아스피린 (Wikipedia): `https://en.wikipedia.org/wiki/Aspirin`

---

*본 보고서는 Solar Pro 4(Upstage)가 SynthEx(Armstrong et al., 2026, arXiv:2608.07454)의 방법론을 참조하여 작성하였으며, 모든 화학적 사실은 Wikipedia, PubChem, 학술 문헌 및 실험실 매뉴얼에 기반합니다.*
