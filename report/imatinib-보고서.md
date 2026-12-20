# 이마티닙 합성 경로 예측 보고서

- **대상 물질**: 이마티닙 (C29H31N7O)
- **SMILES**: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`
- **InChIKey**: `KTUFNOKKBVMGRW-UHFFFAOYSA-N`
- **파이프라인 실행 일시**: 2026-12-19T19:46:37Z (표·그림·숫자를 만든 시각)
- **도구 실행 환경**: conda aizynth-env, WSL Ubuntu, CPU — aizynthfinder 4.4.1 등 예측 모델을 실제로 돌린 곳
- **보고서 생성 환경**: Python 3.13.18, Linux-6.18.44-fc-v3140-x86_64-with-glibc2.39 — 표·그림·숫자를 만든 곳
- **문장 작성**: Solar Pro 4, 하네스 opencode 2.6.1 — 2026-12-21 02:49 — `synthesis-route-report` 스킬이 제시한 자리에만 작성
- **표·그림·숫자**: 파이프라인이 생성 (작성 모델이 만들지 않았다)

## 1. 물질 선정 이유

이마티닙은 BCR-ABL 티로신 인산화효소를 선택적으로 억제하는 만성 골수성 백혈병 치료제임. 2-아닐리노피리미딘 골격을 가지며, 이 골격은 SNAr 반응 한 번으로 만들어짐.

![그림 1. 이마티닙의 구조](../runs/imatinib/route_measured/structures/target.png){width=80%}

*그림 1. 이마티닙의 구조*

구조에서 확인한 사실

- 피리미딘 고리의 C2 자리가 친핵체의 공격을 받는 것은 그 고리 자신의 고리 질소 둘이 C2를 전자가 부족하게 만들기 때문이다. 4번 자리에 붙은 3-피리딜기는 활성화의 주체가 아니다.
- 분자에는 아마이드, 2-아닐리노피리미딘, 3-피리딜, N-메틸피페라진, 톨루엔 고리의 메틸기가 있다.
- 입체중심이 없다.

이마티닙은 2-아닐리노피리미딘 골격을 중심으로 아마이드와 3-피리딜 치환기, N-메틸피페라진, 톨루엔 고리의 메틸기를 함께 지닌다. 피리미딘 고리의 질소 두 개가 C2 자리를 전자 결여로 활성화하므로, 이 자리에 아릴아민이 SNAr로 들어가는 것이 합성의 핵심 단계임.

이 분자는 SNAr, 에스터 아민화, 아마이드 커플링, N-알킬화 등 여러 반응 종류를 포함하므로, 합성 경로·조건·산출율 모델의 적용범위를 함께 시험하기에 적합함.

### 1.1 물성

| 항목 | 값 |
|---|---|
| 분자식 | C29H31N7O |
| 분자량 | 493.62 g/mol |
| 정확질량 | 493.259 |
| cLogP | 4.59 |
| TPSA | 86.3 Å² |
| 수소결합 주개 (HBD) | 2 |
| 수소결합 받개 (HBA) | 7 |
| 회전 가능 결합 | 7 |
| 고리 수 | 5 |
| 방향족 고리 수 | 4 |
| 중원자 수 | 37 |
| 입체중심 | 0 |

## 2. 사용한 모델과 실행 환경

| 모델 | 역할 | 이번 실행에서의 상태 | GitHub |
|---|---|---|---|
| AiZynthFinder | 합성 경로 | **사용함** | https://github.com/MolecularAI/aizynthfinder |
| ASKCOS context_recommender | 반응 조건 | **사용함** | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| Parrot | 반응 조건 | **사용함** | https://github.com/wangxr0526/Parrot |
| rxn_yields (Yield-BERT) | 산출율 | **사용함** | https://github.com/rxn4chemistry/rxn_yields |
| SynthEx | 복잡한 표적에 대한 에이전트형 경로 탐색 | 미수행 — 사유는 표 아래 항목 | https://github.com/schwallergroup/synthex/tree/submission |
| DRFP | differential reaction fingerprint + gradient boosting yield model | **사용함** | https://github.com/reymond-group/drfp |

이번 실행에서 실제로 동작한 모델은 AiZynthFinder, ASKCOS context_recommender, Parrot, rxn_yields (Yield-BERT), DRFP이다. SynthEx는 위 표의 사유로 목표 분자에 돌리지 못했다.

- **SynthEx** 상태(공주님 노트북 기준): 설치됨(`uv sync --python 3.11 --frozen`), 오프라인 데모 PASS(저장된 응답 재생이며 실제 LLM 실행이 아님), 실제 목표 분자 실행은 미수행 — 코드에 Gemini 클라이언트만 있고 Solar 어댑터와 Gemini 키가 없음

경로 탐색은 두 가지로 했다. 주 결과는 **aizynthfinder 4.4.1**를 실제로 돌린 것이고(명령: `aizynthcli --config ~/aizynth_data/config.yml --smiles "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1"`, 재고 `ZINC (aizynthfinder 공개 자료)`), 대조군은 모델 가중치 없이 돌아가는 내장 템플릿 플래너다(`offline-template-planner`, 템플릿 48종, 재고 모형 `surrogate-heuristic`, 최대 깊이 6, 확장 3171회).

SynthEx를 사용하지 못해 에이전트형 경로 탐색 결과를 보고서에서 제외했고, 대신 내장 템플릿 플래너의 경로 2와 3을 대조군으로 함께 실었음.

## 3. 합성 경로

경로 1은 **AiZynthFinder 4.4.1를 실제로 돌려 얻은 결과**이고, 경로 2 이하는 모델 가중치 없이도 돌아가는 내장 템플릿 플래너의 결과다. 두 쪽을 합치지 않고 나란히 싣는다.

| 항목 | 값 | 출처 |
|---|---|---|
| 찾은 경로 수 | 102종 | 실행 기록 |
| 그중 해결된 경로 | 86종 | 실행 기록 |
| 저장된 상위 트리 | 8종 (전부 해결) | `imatinib/raw/aizynth_imatinib.json.gz` |
| 상위 경로 state score | 0.994 | `imatinib/raw/aizynth_imatinib.json.gz` |
| 상위 경로 전구체 | 3종 (재고 3종) | 같은 파일 |
| 재고 모형 | ZINC (aizynthfinder 공개 자료) | 같은 파일 |

AiZynthFinder가 찾은 상위 경로는 state score 0.994로 높고, 전구체가 모두 재고에 들어 있어 실제 출발가능성이 높다. 이 때문에 이 경로를 1순위로 검토할 만함.

### 3.1 경로 1 — 2단계 (AiZynthFinder 실측)

경로 1은 두 단계에 걸쳐 아마이드 결합을 먼저 만든 뒤, 2-클로로피리미딘에 아릴아민을 SNAr로 도입하는 순서로 골격을 세움.

![그림 2. 경로 1의 역합성 트리](../runs/imatinib/route_measured/schemes/route_tree.png){width=82%}

*그림 2. 경로 1의 역합성 트리. 목표 분자가 위, 전구체가 아래이며 화살표 옆에 반응과 조건을 적었다. 수율은 모델이 값을 낸 단계에만 적히고, 적용범위 밖인 단계는 '예측하지 못함'으로 표시된다*

**출발물질 3종**: `COC(=O)c1ccc(CN2CCN(C)CC2)cc1`, `Cc1ccc(N)cc1N`, `Clc1nccc(-c2cccnc2)n1`

![그림 3. 경로 1의 출발물질](../runs/imatinib/route_measured/structures/starting_materials.png){width=76%}

*그림 3. 경로 1의 출발물질*

| 단계 | 반응 | 반응군 | 확장 정책 확률 | AiZynth 자체 분류 |
|---|---|---|---|---|
| 1 | 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드) | `aminolysis` | 0.6081 | 0.0 Unrecognized |
| 2 | 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘) | `snar` | 0.0006 | 0.0 Unrecognized |

반응군 열은 이 스킬이 변환을 읽고 붙인 분류다. AiZynthFinder의 자체 분류기는 두 단계 모두 `0.0 Unrecognized`를 돌려주었으므로, 반응군 이름을 AiZynthFinder가 말한 것처럼 적지 않는다.

각 단계의 반응 SMILES는 실행 결과물의 `results.json`에 있다.

#### 단계 1: 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)

![그림 4. 경로 1 단계 1. 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)](../runs/imatinib/route_measured/schemes/step_01.png){width=66%}

*그림 4. 경로 1 단계 1. 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)*

- 반응물: 4-메틸벤젠-1,3-다이아민 (`Cc1ccc(N)cc1N`), 메틸 4-[(4-메틸피페라진-1-일)메틸]벤조에이트 (`COC(=O)c1ccc(CN2CCN(C)CC2)cc1`)
- 생성물: N-(3-아미노-4-메틸페닐)-4-[(4-메틸피페라진-1-일)메틸]벤즈아마이드 (`Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`)
- 화학적 근거: 메틸 에스터와 아릴 아민이 아마이드로 합쳐진다. 전형적인 에스터 아민화이다.
- 문헌: Deadman et al., Org. Biomol. Chem. 2013, 11, 1766

경로 탐색과 조건 추천은 반응물에 있는 두 아민 중 어느 것이 반응하는지 판정하지 않는다. 이 단계에서 실제로 반응하는 것은 4-메틸벤젠-1,3-다이아민의 아닐린 질소이며, 메틸 피페라진 질소는 관여하지 않는다. 이 판단은 8.4절의 원자매핑 결과에만 근거하고, 경로 탐색이나 조건 추천 자체에는 그 근거가 없다.

#### 단계 2: 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)

![그림 5. 경로 1 단계 2. 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)](../runs/imatinib/route_measured/schemes/step_02.png){width=86%}

*그림 5. 경로 1 단계 2. 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)*

- 반응물: 2-클로로-4-(피리딘-3-일)피리미딘 (`Clc1nccc(-c2cccnc2)n1`), N-(3-아미노-4-메틸페닐)-4-[(4-메틸피페라진-1-일)메틸]벤즈아마이드 (`Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`)
- 생성물: 이마티닙 (`Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`)
- 화학적 근거: 2-클로로피리미딘의 2번 자리는 고리 질소 두 개로 활성화되어 있어 팔라듐 없이도 아릴아민이 치환한다.
- 문헌: Deadman et al., Org. Biomol. Chem. 2013, 11, 1766

경로 1의 2단계에서는 2-클로로-4-(피리딘-3-일)피리미딘의 2번 탄소가 N-(3-아미노-4-메틸페닐)-4-[(4-메틸피페라진-1-일)메틸]벤즈아마이드의 아닐린 질소에게 친핵 공격받아 C–N 결합이 생기고, 염소가 이탈기로 떨어져 나감.

### 3.2 경로 2 — 3단계 (내장 템플릿 플래너)

경로 2는 세 단계로, N-알킬화 → 아마이드 커플링 → SNAr 순서로 골격을 세움.

![그림 6. 경로 2의 역합성 트리](../runs/imatinib/route_2/schemes/route_tree.png){width=58%}

*그림 6. 경로 2의 역합성 트리. 목표 분자가 위, 전구체가 아래이며 화살표 옆에 반응과 조건을 적었다. 수율은 모델이 값을 낸 단계에만 적히고, 적용범위 밖인 단계는 '예측하지 못함'으로 표시된다*

**출발물질 4종**: `CN1CCNCC1`, `Cc1ccc(N)cc1N`, `Clc1nccc(-c2cccnc2)n1`, `O=C(O)c1ccc(CBr)cc1`

| 단계 | 반응 | 반응군 | 템플릿 신뢰도 |
|---|---|---|---|
| 1 | N-alkylation (amine + alkyl halide) | `n_alkylation` | 0.7 |
| 2 | Amide coupling (acid + amine) | `amide_coupling` | 0.92 |
| 3 | SNAr on chloropyrimidine / chloroazine | `snar` | 0.88 |

- **단계 1** 근거: Cheap but over-alkylation and quaternisation are common failure modes. (문헌: Salvatore et al., Tetrahedron 2001, 57, 7785)
- **단계 2** 근거: Highest-frequency disconnection in medicinal chemistry; robust with HATU/EDC. (문헌: Brown & Bostrom, J. Med. Chem. 2016, 59, 4443)
- **단계 3** 근거: Ring nitrogen activates C2/C4; the workhorse step of 2-anilinopyrimidine kinase inhibitors. (문헌: Zimmermann et al., Bioorg. Med. Chem. Lett. 1997, 7, 187)

경로 2의 1단계에서는 `CN1CCNCC1`이 `O=C(O)c1ccc(CBr)cc1`의 벤질 브로마이드 자리를 공격하여 N-알킬 결합이 생긴다. 2단계에서는 `Cc1ccc(N)cc1N`이 같은 카복실산과 아마이드 커플링을 거쳐 아마이드 결합을 만든다. 3단계에서는 그 아닐린 질소(2-아미노-4-메틸아닐린에서 유래)가 `Clc1nccc(-c2cccnc2)n1`의 피리미딘 C2를 SNAr로 치환하여 이마티닙 골격이 완성된다.

### 3.3 경로 3 — 4단계 (내장 템플릿 플래너)

경로 3은 네 단계로, N-알킬화 → 아마이드 커플링 → Boc 탈보호 → SNAr 순서로 골격을 세움.

![그림 7. 경로 3의 역합성 트리](../runs/imatinib/route_3/schemes/route_tree.png){width=58%}

*그림 7. 경로 3의 역합성 트리. 목표 분자가 위, 전구체가 아래이며 화살표 옆에 반응과 조건을 적었다. 수율은 모델이 값을 낸 단계에만 적히고, 적용범위 밖인 단계는 '예측하지 못함'으로 표시된다*

**출발물질 4종**: `CN1CCNCC1`, `Cc1ccc(N)cc1NC(=O)OC(C)(C)C`, `Clc1nccc(-c2cccnc2)n1`, `O=C(O)c1ccc(CBr)cc1`

| 단계 | 반응 | 반응군 | 템플릿 신뢰도 |
|---|---|---|---|
| 1 | N-alkylation (amine + alkyl halide) | `n_alkylation` | 0.7 |
| 2 | Amide coupling (acid + amine) | `amide_coupling` | 0.92 |
| 3 | Boc deprotection (retro: install Boc) | `deprotection` | 0.94 |
| 4 | SNAr on chloropyrimidine / chloroazine | `snar` | 0.88 |

- **단계 1** 근거: Cheap but over-alkylation and quaternisation are common failure modes. (문헌: Salvatore et al., Tetrahedron 2001, 57, 7785)
- **단계 2** 근거: Highest-frequency disconnection in medicinal chemistry; robust with HATU/EDC. (문헌: Brown & Bostrom, J. Med. Chem. 2016, 59, 4443)
- **단계 3** 근거: TFA/DCM or HCl/dioxane; essentially quantitative. (문헌: Greene & Wuts, Protective Groups in Organic Synthesis, 5th ed.)
- **단계 4** 근거: Ring nitrogen activates C2/C4; the workhorse step of 2-anilinopyrimidine kinase inhibitors. (문헌: Zimmermann et al., Bioorg. Med. Chem. Lett. 1997, 7, 187)

경로 3의 1단계에서는 `CN1CCNCC1`이 `O=C(O)c1ccc(CBr)cc1`의 벤질 브로마이드 자리를 공격하여 N-알킬 결합을 만든다. 2단계에서는 `Cc1ccc(N)cc1NC(=O)OC(C)(C)C`의 아닐린 부분이 같은 카복실산과 아마이드 커플링으로 연결된다. 3단계에서는 TFA 또는 HCl 조건으로 Boc기가 떨어져 나가 아닐린이 노출된다. 4단계에서 노출된 아닐린 질소가 `Clc1nccc(-c2cccnc2)n1`의 피리미딘 C2를 SNAr로 치환하여 이마티닙이 완성된다.

### 3.N 경로 비교

| 경로 | 단계 수 | 탐색 근거 | 전체 수율 | 출발물질 수 |
|---|---|---|---|---|
| 1 | 2 | AiZynthFinder 실측 | 내지 않음 | 3 |
| 2 | 3 | 내장 템플릿 플래너 (평균 신뢰도 0.833) | 내지 않음 | 4 |
| 3 | 4 | 내장 템플릿 플래너 (평균 신뢰도 0.86) | 내지 않음 | 4 |

전체 수율 열이 비어 있는 경로는 단계 전부 또는 일부가 수율 모델의 적용범위 밖이라 모델 수율이 없는 경우다. 반응군 전형값을 곱해 채우지 않았다.

경로 1을 추천함. 단계 수가 2로 가장 적고, 두 출발물질이 모두 재고에 있으며, state score가 0.994로 높다. 다만 경로 1의 두 단계 모두 수율 모델의 적용범위 밖이므로, 수율에 근거한 비교는 할 수 없고 단계 수와 출발물질 접근성과 탐색 근거로만 판단함.

## 4. 합성 조건

### 4.1 경로 1의 조건

출처: ASKCOS context_recommender v2 + Parrot (USPTO 모형) — 집 노트북 WSL 실측 출력. 두 모형의 순위는 각자의 것이고 하나로 합치지 않았다. 모형 열이 어느 쪽의 순위인지를 가리킨다.

- ASKCOS context_recommender: 온도는 K로 나와 °C로 바꾼 값이다. 성분 양(amt)은 단위 없는 상대값이라 옮기지 않았다. 시간·분위기는 이 모형이 내지 않는다.
- Parrot: 이 모형은 온도를 내지 않는다. 염기 전용 열이 없어 염기 역할 시약도 reagent 열에 들어온다.

**단계 1 — 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)**

| 모형 | 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) |
|---|---|---|---|---|---|---|
| ASKCOS | 1 | - | - | - | 메탄올 | 48.0 (321.11 K) |
| ASKCOS | 2 | - | - | - | THF | 38.1 (311.26 K) |
| ASKCOS | 3 | - | - | - | 메탄올 + THF | 31.4 (304.56 K) |
| Parrot | 1 | 트라이메틸알루미늄 | - | - | 톨루엔 | 미출력 |
| Parrot | 2 | - | - | - | 메탄올 | 미출력 |
| Parrot | 3 | - | - | 소듐 메톡사이드 | 메탄올 | 미출력 |

**단계 2 — 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)**

| 모형 | 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) |
|---|---|---|---|---|---|---|
| ASKCOS | 1 | - | - | - | 2-프로판올 | 80.0 (353.16 K) |
| ASKCOS | 2 | - | - | - | 1-뷰탄올 | 98.3 (371.42 K) |
| ASKCOS | 3 | - | - | - | 염산 + 2-프로판올 | 80.0 (353.19 K) |
| Parrot | 1 | - | - | DIPEA | DMF | 미출력 |
| Parrot | 2 | p-톨루엔설폰산 + 물 | - | - | 1,4-다이옥세인 | 미출력 |
| Parrot | 3 | - | - | 탄산 포타슘 | DMF | 미출력 |

### 4.2 경로 2의 조건

**단계 1 — N-alkylation (amine + alkyl halide)** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | alkyl halide (1.1 eq) | - | K2CO3 (2 eq) | MeCN or DMF | 50-80 | 4-16 | air |

- 2순위 이하 1건은 실행 결과물의 근거 묶음(evidence)에 있다.

- 주의: Over-alkylation to the tertiary amine or quaternary salt is the main failure mode; use the amine in excess or go through reductive amination instead.
- 기질 경고: Free carboxylic acid: it will consume amine base and can poison Pd.

**단계 2 — Amide coupling (acid + amine)** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | HATU (1.1 eq), DIPEA (3 eq) | - | DIPEA | DMF | 20-25 | 2-16 | air |

- 2순위 이하 2건은 실행 결과물의 근거 묶음(evidence)에 있다.

- 주의: With more than one free NH2 the acylation is not chemoselective; protect the less reactive nitrogen or run the coupling before the amine is unmasked.
- 기질 경고: Free carboxylic acid: it will consume amine base and can poison Pd.
- 기질 경고: Free aniline NH2: competes in acylations and coordinates Pd.

**단계 3 — SNAr on chloropyrimidine / chloroazine** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | - | - | DIPEA (2 eq) | n-BuOH or i-PrOH | 80-110 | 4-24 | air |

- 2순위 이하 2건은 실행 결과물의 근거 묶음(evidence)에 있다.

- 주의: Fluoride beats chloride as the leaving group here, because addition and not C-X cleavage is rate-determining.
- 주의: On a dichloroazine the 4-position reacts before the 2-position; running the reaction cold preserves the second chloride for a later step.
- 기질 경고: Free aniline NH2: competes in acylations and coordinates Pd.
- 기질 경고: Aryl halide: can be hydrodehalogenated under hydrogenation.

### 4.3 경로 3의 조건

**단계 1 — N-alkylation (amine + alkyl halide)** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | alkyl halide (1.1 eq) | - | K2CO3 (2 eq) | MeCN or DMF | 50-80 | 4-16 | air |

- 2순위 이하 1건은 실행 결과물의 근거 묶음(evidence)에 있다.

- 주의: Over-alkylation to the tertiary amine or quaternary salt is the main failure mode; use the amine in excess or go through reductive amination instead.
- 기질 경고: Free carboxylic acid: it will consume amine base and can poison Pd.

**단계 2 — Amide coupling (acid + amine)** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | HATU (1.1 eq), DIPEA (3 eq) | - | DIPEA | DMF | 20-25 | 2-16 | air |

- 2순위 이하 2건은 실행 결과물의 근거 묶음(evidence)에 있다.

- 주의: With more than one free NH2 the acylation is not chemoselective; protect the less reactive nitrogen or run the coupling before the amine is unmasked.
- 기질 경고: Free carboxylic acid: it will consume amine base and can poison Pd.
- 기질 경고: Free aniline NH2: competes in acylations and coordinates Pd.

**단계 3 — Boc deprotection (retro: install Boc)** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | TFA (20-50% v/v) | - | - | DCM | 0 to 25 | 0.5-3 | air |

- 2순위 이하 2건은 실행 결과물의 근거 묶음(evidence)에 있다.

- 기질 경고: Free aniline NH2: competes in acylations and coordinates Pd.

**단계 4 — SNAr on chloropyrimidine / chloroazine** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | - | - | DIPEA (2 eq) | n-BuOH or i-PrOH | 80-110 | 4-24 | air |

- 2순위 이하 2건은 실행 결과물의 근거 묶음(evidence)에 있다.

- 주의: Fluoride beats chloride as the leaving group here, because addition and not C-X cleavage is rate-determining.
- 주의: On a dichloroazine the 4-position reacts before the 2-position; running the reaction cold preserves the second chloride for a later step.
- 기질 경고: Free aniline NH2: competes in acylations and coordinates Pd.
- 기질 경고: Aryl halide: can be hydrodehalogenated under hydrogenation.


![그림 8. 경로 1의 단계별 조건 추천 비교](../runs/imatinib/figures/condition_agreement_route1.png){width=80%}

*그림 8. 경로 1의 단계별 조건 추천 비교. 왼쪽 ASKCOS context_recommender, 오른쪽 Parrot, 각각 상위 3건이고 선은 순위에 상관없이 두 모형이 공유하는 성분을 잇는다. 각 단계의 머리말은 1순위끼리 겹치는지를 따로 말한다. ASKCOS는 시약·촉매·염기를 내지 않는다. Parrot는 촉매를 내지 않는다. 단계 1, 단계 2에서는 두 모형의 1순위가 성분을 하나도 공유하지 않는다. 같은 반응의 조건을 다르게 고른 것이 아니라 서로 다른 반응을 제안한 것이다. 학습 자료가 다르기 때문이다(ASKCOS는 Reaxys 계열, Parrot은 USPTO). 어느 쪽이 맞는지는 이 그림이 말하지 못하므로 한쪽으로 합치지 않고 둘 다 싣는다.*

ASKCOS와 Parrot의 1순위 조건은 단계 1과 단계 2 모두에서 서로 다른 반응을 제안한다. 이는 ASKCOS가 Reaxys 계열 자료로 조건 모형을 학습했고 Parrot은 USPTO 자료로 학습했기 때문이며, 이 차이가 그림 8에 그대로 나타난다. 기질이 가진 자유 카복실산과 자유 아닐린 NH2는 조건 선택을 제약한다. 자유 카복실산은 염기 시약을 소모하고 Pd를 독성화할 수 있으며, 자유 아닐린 NH2는 아실화에서 경쟁하고 Pd와 배위한다. 이 결과만으로는 두 모형 중 어느 쪽이 더 정확하다고 가릴 수 없으므로, 한쪽으로 합치지 않고 둘 다 그대로 실었음.

## 5. 산출율

**적용범위 안에서는 같은 모델이 수율을 낸다**

| 반응 | 적용범위 판정 | 실제 수율 | 같은 체크포인트의 예측 |
|---|---|---|---|
| Buchwald-Hartwig HTE 격자 안의 반응 1건 (적용범위 내) | 적용범위 내 | 73.14 % | 83.52 % |

체크포인트는 `buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10`로 아래 경로들에 쓴 것과 같고, 입력은 학습 때와 같은 형식이다. 같은 모델을 이 보고서의 단계들에 돌린 결과가 아래의 '예측하지 못함'이며, 판정 수치는 각 경로의 적용범위 표에 있다. 이 반응의 네 가지 입력 형식과 그 차이는 6.3절에 있다.

### 5.1 경로 1

**수율 모델의 출력**

| 단계 | 반응 | 모델 수율 | 낸 모델 |
|---|---|---|---|
| 1 | 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드) | 예측하지 못함 | — |
| 2 | 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘) | 예측하지 못함 | — |

**전체 수율은 내지 않았다.** 2단계 중 2단계가 적용범위 밖이라 모델 수율이 없다. 반응군 전형값을 곱해 전체 수율을 만들지 않는다.

이 경로의 2단계에 해당하는 반응군 전형값은 `references/class_priors.json`에 있다. 모델 출력이 아니고 값마다 서지를 달 수 없어 본문에 옮기지 않는다.

**문헌이 보고한 수율 — 이 보고서가 낸 값이 아니다**

| 문헌 반응 | 문헌 수율 | 이 경로와 같은가 | 출처 |
|---|---|---|---|
| 2-chloro-4-(pyridin-3-yl)pyrimidine + 아릴 아민 (C-N 결합 형성, 최종 단계) | 84 % | 문헌은 이 결합을 Pd 촉매 Buchwald-Hartwig로 만든다. 이 보고서의 경로는 촉매 없는 SNAr로 제안했다. 2-클로로피리미딘은 SNAr도 가능하나 문헌 수율과는 기구가 다르다. | Deadman et al. 2013 |

전체 인용은 부록 B에 있다.

경로 1의 두 단계는 모두 Buchwald-Hartwig 모델의 적용범위 밖이다. 반응 종류가 비슷해 보여도 성분 구성이 학습 그리드와 어긋나므로, 모델이 수율을 내지 못했다. 그래서 이 경로의 전체 수율은 내지 않았고, 문헌에 84 %가 보고되어 있더라도 그 값은 Pd 촉매 Buchwald-Hartwig 기준이므로 촉매 없는 SNAr 경로와는 직접 비교할 수 없다. 적용범위 안인 Buchwald-Hartwig HTE 반응 1건에서는 같은 체크포인트가 수율을 냈고, 이 경로에서는 판정만 냈다는 점이 이 차이를 보여준다.

#### 적용범위 판정

| 단계 | 성분 구성 검사 | 최대 Tanimoto | 판정 |
|---|---|---|---|
| 1 | 불일치 2개 | 0.085 | 적용범위 밖 — 예측하지 못함 |
| 2 | 불일치 2개 | 0.06 | 적용범위 밖 — 예측하지 못함 |


**실제로 돌린 수율 모델이 무엇을 돌려주었는가**

| 단계 | 모델 | 원시 출력 | 보고서에 수율로 썼는가 | 사유 |
|---|---|---|---|---|
| 1 | rxn_yields (Yield-BERT) — 집 노트북 실측 | 48.7 % | 아니오 | 반응군 불일치: 아릴 할라이드 + N-H 아민 C-N 커플링이 아님 |
| 1 | drfp-xgboost (Buchwald-Hartwig HTE grid) | 없음 | 아니오 | 적용범위 밖 — 예측하지 못함 |
| 2 | rxn_yields (Yield-BERT) — 집 노트북 실측 | 40.6 % | 아니오 | 성분 구성 불일치: 학습 자료의 Ligand에 해당하는 성분 없음 |
| 2 | drfp-xgboost (Buchwald-Hartwig HTE grid) | 없음 | 아니오 | 적용범위 밖 — 예측하지 못함 |

원시 출력 열의 값은 **수율이 아니다.** 적용범위 밖에서 모델이 그래도 내놓은 숫자이며, 그 숫자를 수율로 옮겨 적지 않았다는 사실을 남기려고 싣는다. 두 모델 모두 Buchwald-Hartwig HTE 격자로만 학습했으므로 같은 게이트를 지난다.


![그림 9. 경로 1의 단계별 적용범위 판정](../runs/imatinib/figures/applicability_route1.png){width=68%}

*그림 9. 경로 1의 단계별 적용범위 판정. 2단계 중 0단계가 적용범위 안이다. 판정은 두 조건을 모두 만족해야 통과한다. 하나는 입력 성분 구성(할라이드·아민·촉매·리간드·염기·첨가제)이 학습 그리드 어휘에 있을 것, 다른 하나는 학습 반응과의 최대 DRFP Tanimoto 유사도가 0.40 이상일 것이다. 막대는 유사도만 보여주므로 판정 결과는 각 막대 위에 따로 적었다. 근거: Buchwald-Hartwig HTE (Dreher & Doyle) 학습 그리드 어휘와 `models/drfp_bh_domain.json`.*

경로 1의 두 단계는 반응 종류가 Buchwald-Hartwig 계열과 가까워 보여도, 성분 구성이 학습 그리드 어휘와 맞지 않아 적용범위 밖이다. 반응군이 같다는 것만으로는 수율 예측이 통하지 않으며, 그래서 이 경로에는 모델 수율이 없다. 그림 9의 유사도도 0.40에 크게 못 미치므로, 이 단계의 수율은 문헌 전형값을 참고할 수는 있어도 모델 예측값으로 읽을 수 없음.

### 5.2 경로 2

**수율 모델의 출력**

| 단계 | 반응 | 모델 수율 | 낸 모델 |
|---|---|---|---|
| 1 | N-alkylation (amine + alkyl halide) | 예측하지 못함 | — |
| 2 | Amide coupling (acid + amine) | 예측하지 못함 | — |
| 3 | SNAr on chloropyrimidine / chloroazine | 예측하지 못함 | — |

**전체 수율은 내지 않았다.** 3단계 중 3단계가 적용범위 밖이라 모델 수율이 없다. 반응군 전형값을 곱해 전체 수율을 만들지 않는다.

이 경로의 3단계에 해당하는 반응군 전형값은 `references/class_priors.json`에 있다. 모델 출력이 아니고 값마다 서지를 달 수 없어 본문에 옮기지 않는다.

이 경로의 3단계도 모두 적용범위 밖이다. 단계별 판정 수치는 실행 결과물의 `results.json`에 있다.

경로 2의 세 단계는 모두 Buchwald-Hartwig 모델의 적용범위 밖이며, 그래서 모델 수율이 없다. 반응 종류가 달라 보이는 단계에서도 성분 구성이 학습 그리드와 어긋나면 수율로 읽을 수 없고, 이 경로에서는 그 사실이 세 단계 모두에 해당함.

### 5.3 경로 3

**수율 모델의 출력**

| 단계 | 반응 | 모델 수율 | 낸 모델 |
|---|---|---|---|
| 1 | N-alkylation (amine + alkyl halide) | 예측하지 못함 | — |
| 2 | Amide coupling (acid + amine) | 예측하지 못함 | — |
| 3 | Boc deprotection (retro: install Boc) | 예측하지 못함 | — |
| 4 | SNAr on chloropyrimidine / chloroazine | 예측하지 못함 | — |

**전체 수율은 내지 않았다.** 4단계 중 4단계가 적용범위 밖이라 모델 수율이 없다. 반응군 전형값을 곱해 전체 수율을 만들지 않는다.

이 경로의 4단계에 해당하는 반응군 전형값은 `references/class_priors.json`에 있다. 모델 출력이 아니고 값마다 서지를 달 수 없어 본문에 옮기지 않는다.

이 경로의 4단계도 모두 적용범위 밖이다. 단계별 판정 수치는 실행 결과물의 `results.json`에 있다.

경로 3의 네 단계는 모두 적용범위 밖이며, 그래서 모델 수율이 없다. 아마이드 커플링이나 Boc 제거처럼 흔하게 쓰이는 반응이라도, 수율 모델이 학습한 Buchwald-Hartwig 격자 밖의 성분 구성이면 예측값을 믿을 수 없음.

## 6. AI 모델의 성능과 한계

### 6.1 모델별 정량 성능

| 모델 | 자료 | split | R² | RMSE | MAE |
|---|---|---|---|---|---|
| DRFP + XGBoost | Buchwald-Hartwig HTE (Dreher & Doyle) | FullCV_01 held-out 1187건 | 0.9492 | 6.216 % | 4.15 % |
| Yield-BERT (rxn_yields) | Buchwald-Hartwig HTE (Dreher & Doyle) | FullCV_01 held-out 1187건 (동일 split) | 0.9483 | 6.27 % | 4.207 % |
| DRFP + RandomForest | AstraZeneca ELN 실험 기록 | held-out | 0.2315 | — | 20.80 % (기준선 26.36 %) |

위 표의 마지막 줄은 **다른 자료**에서 나온 값이다. 앞의 줄들과 나란히 놓고 모델의 우열을 말할 수 없다. HTE 평판 자료는 성분 격자가 고르고 측정이 한 실험실에서 나와 쉽고, ELN 기록은 조건이 제각각이라 어렵다.


![그림 10. 수율 모델의 held-out R². 막대마다 자료와 split을 함께 적었다](../runs/imatinib/figures/model_benchmarks.png){width=58%}

*그림 10. 수율 모델의 held-out R². 막대마다 자료와 split을 함께 적었다. 위 두 막대는 Buchwald-Hartwig HTE 평판 자료(Dreher & Doyle) FullCV_01 held-out 1,187건이고, 아래 막대는 AstraZeneca ELN 실험 기록 held-out이다. 서로 다른 자료이므로 같은 축 위에 있다고 해서 모델의 우열을 뜻하지 않는다. 같은 split에서 DRFP+XGBoost와 Yield-BERT가 각각 0.9492, 0.9483으로 일치한다는 점이, 높은 값이 누출이 아니라 자료 자체의 균질함에서 온다는 근거다.*


![그림 11. Buchwald-Hartwig HTE (Dreher & Doyle) FullCV_01 held-out 1,187건에 대한 측정 수율 대 예측 수율](../runs/imatinib/figures/parity_heldout.png){width=58%}

*그림 11. Buchwald-Hartwig HTE (Dreher & Doyle) FullCV_01 held-out 1,187건에 대한 측정 수율 대 예측 수율. 점선은 완전 일치선이다. DRFP + XGBoost R² 0.9492, Yield-BERT (rxn_yields) R² 0.9483. 두 모델은 서로 독립이지만 같은 split에서 거의 같은 값을 낸다. 이 그림은 모델이 적용범위 안에서는 잘 맞는다는 근거이며, 이마티닙 각 단계가 적용범위 밖이라는 판정과 함께 읽어야 한다. 출처: 이 과제에서 직접 학습·평가한 결과(`models/drfp_bh_metrics.json`, `models/rxn_yields_validation.json`).*

HTE 평판 자료는 성분 격자가 고르고 한 실험실에서 측정되어 예측이 쉽기 때문에 두 모델이 비슷한 높은 R²를 낸다. 반면 AstraZeneca ELN 기록은 실험 조건이 제각각이라 같은 계열의 DRFP+RandomForest도 R²가 낮다. 이 비교로 말할 수 있는 것은 자료의 난이도 차이까지이며, 서로 다른 자료 위의 숫자를 나란히 놓고 모델의 우열을 가를 수는 없음.

### 6.2 실패 사례와 설치 우회

- 가중치 내려받기가 zenodo·dropbox·drive 호스트 차단으로 실패했고, 내려받은 파일이 HTML이어서 BadGzipFile이 난 사례가 있었다.
- aizynthfinder 설치 중 numpy 충돌이 있었고, `pyarrow==18.1.0`, `dask==2026.8.0`으로 맞춰 해결했다.
- 적용범위 게이트가 한쪽 모델에만 걸려 있던 버그가 있었고, 이 때문에 두 모델을 함께 판정해야 하는 단계가 있었다.
- SynthEx는 Gemini 클라이언트만 있고 Solar 어댑터와 Gemini 키가 없어 목표 분자에 돌리지 못했다. 그 결과 에이전트형 경로 탐색 수치를 보고서에서 제외했다.

**공식 설치 방법과 다르게 설치한 도구**

- **ASKCOSv2 context_recommender** — ASKCOSv2는 Docker 이미지로 배포된다. 공식 안내는 전체 스택을 docker compose로 올리는 방법이다. Docker 없이 WSL에서 context_recommender 서비스만 conda 환경에 직접 설치하고 uvicorn으로 띄웠다. 필요한 것은 조건 추천 엔드포인트 하나뿐이고, 노트북 WSL에서 전체 스택을 올리는 것보다 가볍다.
  절차: conda 환경 `context-env`를 만들고 저장소의 의존성을 설치한다 → `scripts/download_trained_models.sh`로 학습 가중치를 내려받는다 → `uvicorn app.main:app --port 9901`로 서비스를 띄운다 → `ASKCOS_CONTEXT_URL=http://127.0.0.1:9901`을 주고 파이프라인을 돌린다
  이 경로에서 확인한 것: 온도 단위가 켈빈이다; 성분 양(amt)에는 단위가 없다; 시간과 분위기는 이 모형이 내지 않는다.
  이 경로로 이마티닙 2단계의 조건 추천을 실제로 받았다. 원본 출력은 imatinib/raw/askcos_raw.json.

### 6.3 입력 표기에 대한 민감도

체크포인트 `buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10`로, 적용범위 안의 같은 반응 1건(실제 수율 73.14 %)을 네 가지로 적어 넣은 결과다.

| 성분 순서 | Pd 표기 | 예측 수율 |
|---|---|---|
| 학습 형식 | 원문 표기 | 83.52 % |
| 학습 형식 | 정규화 | 83.19 % |
| 다른 순서 | 원문 표기 | 77.18 % |
| 다른 순서 | 정규화 | 76.65 % |

성분 순서만 바꿨을 때의 변화는 6.34~6.54 %p이고, Pd 전촉매의 원자 표기만 바꿨을 때는 0.33~0.53 %p다.

토크나이저 문제는 아니다. 두 입력 문자열 모두 203 토큰, '>>'는 한 토큰, [UNK] 0개였다.

성분 순서가 주원인이고 Pd 원자 표기의 영향은 작다. 반응 1건에서 확인한 결과이므로 평균 효과나 어느 형식이 더 정확한지는 말할 수 없다. 입력은 학습 때와 같은 generate_buchwald_hartwig_rxns 형식을 유지한다.


![그림 12. 적용범위 안의 같은 반응 1건(실제 수율 73.14 %)을 네 가지 표기로 넣었을 때의 Yield-BERT 예측값](../runs/imatinib/figures/input_sensitivity.png){width=60%}

*그림 12. 적용범위 안의 같은 반응 1건(실제 수율 73.14 %)을 네 가지 표기로 넣었을 때의 Yield-BERT 예측값. 성분 순서만 바꾸면 6.34~6.54 %p 움직이고, Pd 전촉매 원자 표기만 바꾸면 0.33~0.53 %p 움직인다. 출처: references/input_sensitivity.json (공주님 집 노트북 실측). 반응 1건의 결과이므로 평균 효과나 어느 표기가 더 정확한지는 말할 수 없다.*

같은 반응, 같은 체크포인트인데도 입력 문자열을 어떻게 적느냐에 따라 Yield-BERT 예측값이 움직인다. 그 차이는 주로 성분 순서에서 오고, Pd 전촉매의 원자 표기 차이는 작다. 반응 1건의 결과이므로 결론은 입력이 표기 방식에 민감하다는 것까지이며, 토크나이저 문제는 아님을 확인했다.

### 6.4 구조적 한계

템플릿 기반 탐색은 라이브러리 48종에 없는 골격은 만들지 못하므로, 파클리탁셀처럼 큰 고리와 많은 입체중심을 가진 분자에서는 경로 탐색이 실패한다. 재고 모형은 실제 카탈로그가 아니라 탐색용 대리 모형이며, 실제 구매 가능 여부를 보장하지 않는다. 수율 모델은 Buchwald-Hartwig HTE 격자에만 적용범위가 좁아, 이마티닙의 단계 대부분은 예측을 받지 못한다. 어느 모델도 위치선택성, 입체선택성, 보호기 전략을 검사하지 않으며, 조건 추천은 기질 특이적이지 않고 반응 종류 수준에서 나온다.

## 7. 결론

경로 1을 추천함. 근거는 단계 수가 2로 가장 적고, 출발물질이 모두 재고에 있으며, state score가 0.994로 높다는 점임. 수율이 근거에서 빠지는 까닭은 모든 단계가 적용범위 밖이라 모델 수율이 없기 때문임.

실험자는 먼저 두 아민 중 어느 것이 반응하는지 원자매핑으로 확인하고, 문헌의 Pd 촉매 Buchwald-Hartwig 수율은 이 경로의 SNAr와 기구가 다르다는 점을 확인해야 함.

경로와 조건의 구조는 믿을 수 있으나, 수율과 조건의 정확성은 문헌 확인이 필요함. 모델이 내지 못한 수율 자리에 문헌 전형값을 참고하되, 그것이 이 기질에 대한 예측이 아니라는 점을 구분해야 함.

## 8. 추가 분석

### 8.1 EPI Suite 끓는점·녹는점과 반응 온도


![그림 13. 경로 1에 등장하는 화학종 6종의 녹는점·끓는점과 각 단계의 권장 반응온도](../runs/imatinib/figures/temperature_vs_phase_route1.png){width=66%}

*그림 13. 경로 1에 등장하는 화학종 6종의 녹는점·끓는점과 각 단계의 권장 반응온도. 권장 반응온도가 녹는점보다 낮은 화학종: Cc1ccc(N)cc1N (단계 1), COC(=O)c1ccc(CN2CCN(C)CC2)cc1 (단계 1), Cc1ccc(NC(=O)c2ccc(CN3CCN(C)C… (단계 1) 외 3종. 다만 이 비교는 순물질 기준이고 용매에 녹는 것은 계산에 넣지 않았으므로, 용액 반응에서는 문제가 되지 않는 경우가 대부분이다. 무용매 조건일 때만 실제 제약이 된다. 조회한 끓는점이 500°C를 넘는 화학종: Cc1ccc(NC(=O)c2ccc(CN3CCN(C)C… (단계 1), Cc1ccc(NC(=O)c2ccc(CN3CCN(C)C… (단계 2), Cc1ccc(NC(=O)c2ccc(CN3CCN(C)C… (단계 2). EPI Suite MPBPWIN도 추정 모듈이고 이 크기의 분자는 어느 기여도법으로도 외삽이므로, 이 값은 '매우 높다' 이상으로 읽지 않는다. 녹는점과 끓는점은 모두 EPI Suite v4.11 MPBPWIN으로 직접 조회한 값이다. 분해 온도는 어느 방법으로도 추정하지 않았으므로, 끓는점 아래라는 것이 그 온도에서 안전하다는 뜻은 아니다.*

| 단계 | 화학종 | 녹는점 (°C) | 끓는점 (°C) | 반응온도 (°C) | 출처 |
|---|---|---|---|---|---|
| 1 | Cc1ccc(N)cc1N | 67.32 | 270.43 | 48.0 | EPI Suite 조회 |
| 1 | COC(=O)c1ccc(CN2CCN(C)CC2)cc1 | 116.99 | 341.04 | 48.0 | EPI Suite 조회 |
| 1 | Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N | 230.32 | 537.93 | 48.0 | EPI Suite 조회 |
| 2 | Clc1nccc(-c2cccnc2)n1 | 110.8 | 317.56 | 80.0 | EPI Suite 조회 |
| 2 | Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N | 230.32 | 537.93 | 80.0 | EPI Suite 조회 |
| 2 | Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1 | 313.38 | 715.75 | 80.0 | EPI Suite 조회 |


출처 열의 'EPI Suite 조회'는 EPI Suite v4.11 MPBPWIN 직접 조회값(6/6행), '대체 추정'은 Joback 기여도법(끓는점)과 Stein-Brown 보정(녹는점)의 값이다. 이 5종에서 대체 추정이 조회값과 벌어진 폭은 끓는점 18.9~314.5°C, 녹는점 46.2~531.8°C였다. 분자가 클수록 벌어진다. 이 보고서가 대체 추정을 조회값과 같은 자격으로 쓰지 않는 근거다. 종별 값은 `estimates.json`에 있다.

원자료: 실행 결과물의 `estimates.csv`

단계 1의 반응온도 48.0 °C에서는 세 화학종 모두 녹는점보다 낮아 고체로 남고, 단계 2의 80.0 °C에서도 두 화학종의 녹는점보다 낮아 고체 상태임. 끓는점은 모두 반응온도보다 훨씬 높아 날아갈 위험은 없음. 이 표의 모든 값은 EPI Suite v4.11 MPBPWIN 직접 조회값이며, 분해 온도는 추정하지 않았으므로 끓는점 아래라는 사실만으로 그 온도에서 안전하다고 읽을 수는 없음.

### 8.2 MOPAC 양자 계산

**방법 검증 — 실제로 실행한 MOPAC v23.2.5 계산**

키워드: `PM6 PKA BONDS CHARGE=0 (수용액 보정이 필요한 경우 EPS=78.4 추가)` · 실행: 학교 PC (WSL), 2026-09-30 · 원본 출력: `MOPAC_7_structures/pka_pm6/`

| 분자 | 자리 | pKa | 결과 종류 | 방법 |
|---|---|---|---|---|
| 아스피린 | 카복실산 O–H (원자 21) | 3.752 | MOPAC 계산값 | PM6 PKA BONDS CHARGE=0 |
| 아세트아미노펜 | 페놀 O–H (원자 20) | 9.416 | MOPAC 계산값 | PM6 PKA BONDS CHARGE=0 |
| 벤조카인 | 아민의 짝산 (N 자리) | 0.133 | 탐색적 추정 — 보고서 본문에 쓰지 않음 | PM6 EPS=78.4, 아닐린(pKa 4.60) 기준 상대 엔탈피 순환 |
| 벤조카인 | 아민의 짝산 (N 자리) | 2.51 | 참고값 — 계산하지 않음 | PubChem (CRC / Perrin) |
| 카페인 | 짝산 | 0.7 | 참고값 — 계산하지 않음 | PubChem |
| 카페인 | 약산 해리 | 14.0 | 참고값 — 계산하지 않음 | PubChem |

판정 규칙: PM6의 PKA 키워드는 가장 산성인 수소가 O–H일 때만 pKa를 낸다. N–H 자리만 있으면 '계산 불가', 산성 O–H도 N–H도 없으면 '해당 없음'으로 적는다. 질소 자리를 열역학 순환으로 억지로 구한 값은 신뢰할 수 없으므로 보고서 본문에 쓰지 않는다.

| 구조 | 상태 | 생성열 (kcal/mol) | HOMO (eV) | LUMO (eV) | 쌍극자 (D) | pKa 판정 |
|---|---|---|---|---|---|---|
| 이마티닙 | 완료 | 85.15559 | -8.451 | -0.711 | 6.44 | 계산 불가 — N–H 자리만 있음. PM6로 N–H pKa를 내지 않는다 |
| route1_sm1 | 완료 | -59.04889 | -8.583 | -0.531 | 2.058 | 해당 없음 — 산성 O–H도 N–H도 없음 |
| route1_sm2 | 완료 | 10.02122 | -7.989 | 0.652 | 2.708 | 계산 불가 — N–H 자리만 있음. PM6로 N–H pKa를 내지 않는다 |
| route1_sm3 | 완료 | 75.70444 | -10.109 | -1.444 | 4.855 | 해당 없음 — 산성 O–H도 N–H도 없음 |
| route2_sm1 | 완료 | -0.13904 | -8.744 | 2.618 | 2.747 | 계산 불가 — N–H 자리만 있음. PM6로 N–H pKa를 내지 않는다 |
| route2_sm4 | 완료 | -69.48654 | -10.131 | -1.232 | 2.613 | O–H 1자리에 대해 PM6 pKa 계산 가능 |
| route3_sm2 | 완료 | -103.79923 | -8.191 | 0.321 | 2.168 | 계산 불가 — N–H 자리만 있음. PM6로 N–H pKa를 내지 않는다 |

위 7종은 이 보고서를 만든 실행에서 MOPAC v23.2.5로 직접 계산했다. 키워드는 `PM6 EF PRECISE GNORM=0.1 CHARGE={charge} SINGLET`이고, 입력 구조는 RDKit ETKDGv3(고정 시드) + MMFF 최적화 결과다. 원본 `.mop`·`.out`·`.arc`는 실행 결과물의 `mopac/`에 그대로 두었다.


![그림 14. MOPAC v23.2.5 PM6로 계산한 HOMO·LUMO와 그 간격](../runs/imatinib/figures/mopac_frontier.png){width=70%}

*그림 14. MOPAC v23.2.5 PM6로 계산한 HOMO·LUMO와 그 간격. 목표 분자와 세 경로의 출발물질을 같은 키워드(`PM6 EF PRECISE GNORM=0.1 CHARGE={charge} SINGLET`)로 계산했다. 간격이 가장 좁은 것은 이마티닙(7.74 eV)다. 값은 단일 구조의 PM6 계산이며 용매 효과를 넣지 않았다. 출처: 실행 결과물의 `mopac/summary.json`.*

원자료: 실행 결과물의 `summary.csv`

pKa 판정 열에서 O–H 자리만 PM6로 계산할 수 있고, N–H만 있으면 '계산 불가', 둘 다 없으면 '해당 없음'이다. 이마티닙은 N–H 자리만 있어 pKa를 내지 못한다. 생성열과 HOMO·LUMO 간격은 단일 구조 PM6 계산이며 용매 효과가 들어 있지 않다. 그림에서 간격이 가장 좁은 이마티닙은 HOMO와 LUMO가 모두 음이고 그 차이가 7.74 eV로 가장 작다.

### 8.3 3차원 구조와 반응물 접근성

| 단계 | 역할 | 원자 | 5 Å 내 이웃 | SASA (Å²) | 기준 SASA (Å²) | 상대 노출도 |
|---|---|---|---|---|---|---|
| 2 | 친핵체 | N | 14 | 5.12 | 4.56 | 1.123 |
| 2 | 친전자체 | C | 9 | 6.7 | 6.9 | 0.971 |


![그림 15. 상대 노출도 지표의 대조군](../runs/imatinib/figures/accessibility_controls.png){width=62%}

*그림 15. 상대 노출도 지표의 대조군. 아닐린을 기준(1.000)으로 ortho 치환기를 키우며 같은 방법으로 계산했다. 메틸과 아이소프로필에서는 값이 거의 움직이지 않고 2,6-다이-tert-뷰틸아닐린에서야 0.673로 떨어진다. 그러므로 8.3절의 '노출됨'은 '입체적으로 전혀 문제가 없다'가 아니라 'tert-뷰틸급 장애는 없다'로 읽어야 한다. 출처: references/accessibility_validation.json (ETKDGv3 고정 시드 + MMFF, 단일 입체배좌, rdFreeSASA).*


![그림 16. BIOVIA Discovery Studio Visualizer v25.1.0.24284로 연 `route1_step2_nucleophile.sdf`의 입체배좌](../runs/imatinib/figures/trimmed_dsv_route1_step2_nucleophile_N6.png){width=54%}

*그림 16. BIOVIA Discovery Studio Visualizer v25.1.0.24284로 연 `route1_step2_nucleophile.sdf`의 입체배좌. 경로 1 2단계 친핵체이고, 표시한 원자는 N6이며 SASA 5.12 Å², 상대 노출도 1.123이다. 표시 방식: 분자 전체를 CPK(공간채움)로 표시하고 노란색 단색으로 칠한 뒤, 반응점 질소 N6만 초록색으로 구분했다. 초록색 질소가 2단계에서 피리미딘 C2를 공격하는 아닐린 질소이고, 분자 표면에 드러나 있다. 8.3절 표의 SASA를 잰 파일과 같은 파일이므로 표의 숫자와 같은 구조다. 출처: 직접 캡처, 선언은 `extra/dsv_captures.json`.*


![그림 17. BIOVIA Discovery Studio Visualizer v25.1.0.24284로 연 `route1_step2_electrophile.sdf`의 입체배좌](../runs/imatinib/figures/trimmed_dsv_route1_step2_electrophile_C2.png){width=54%}

*그림 17. BIOVIA Discovery Studio Visualizer v25.1.0.24284로 연 `route1_step2_electrophile.sdf`의 입체배좌. 경로 1 2단계 친전자체이고, 표시한 원자는 C2이며 SASA 6.7 Å², 상대 노출도 0.971이다. 표시 방식: 분자 전체를 CPK(공간채움)로 표시하고 원소별 색을 유지한 채, 반응점 탄소 C2만 자홍색으로 구분했다. 자홍색 C2가 2단계 SNAr에서 치환되는 탄소이고, 바로 옆 초록색이 이탈기 염소, 양옆 파란색이 피리미딘 고리 질소다. 8.3절 표의 SASA를 잰 파일과 같은 파일이므로 표의 숫자와 같은 구조다. 출처: 직접 캡처, 선언은 `extra/dsv_captures.json`.*

원자료: 실행 결과물의 `accessibility.csv`

상대 노출도는 같은 작용기를 가진 기준 분자의 SASA로 나눈 값이며, 0.90 이상이면 노출, 0.70 미만이면 가려짐으로 읽는다. 단계 2의 친핵체 N은 상대 노출도 1.123으로 노출되어 있고, 친전자체 C도 0.971으로 노출됨. 이 값은 단일 입체배좌 하나만 본 결과라는 한계가 있다. 대조군에서는 아닐린, 2,6-다이메틸아닐린, 다이-tert-뷰틸 계열로 갈수록 상대 노출도가 떨어져 지표의 의미를 확인할 수 있다. 그림 16의 초록색 질소와 그림 17의 자홍색 탄소가 표에서 잰 반응점과 같은 파일이며, 화면에서 보이는 노출 상태가 표의 상대 노출도와 맞물린다.

### 8.4 원자매핑으로 본 단계별 신뢰도

| 단계 | 반응 | 신뢰도 | 결합이 바뀐 원자 |
|---|---|---|---|
| 1 | 에스터 아민화 | 0.8977 | N6 (+7), C7 (+6) |
| 2 | 방향족 친핵 치환 | 0.906 | N25 (+26), C26 (+25) |

`N6 (+7)`은 RXNMapper가 6번으로 매긴 질소가 7번 탄소와 새 결합을 얻었다는 뜻이다.

원자료: 실행 결과물의 `atom_mapping.json`

결합이 바뀐 원자는 어느 원자가 새 결합을 얻거나 잃는지 보여준다. 1단계에서는 N6가 C7과 새 결합을 얻어 아마이드가 만들어지고, 2단계에서는 N25가 C26과 새 결합을 얻어 SNAr가 진행된다. 두 단계가 서로 다른 아닐린 질소를 쓴다는 점이 원자매핑에서 드러나며, 이것이 앞서 조건 추천과 경로 탐색이 판정하지 못한 반응 질소 선택의 근거다. 신뢰도는 모델이 낸 값이며 이 보고서는 보정하지 않았다.

### 8.5 하네스별 결과물 비교

| 하네스 | 회차 | 실행 시각 | 결과 |
|---|---|---|---|
| opencode + solar-pro4 | 1 | 2026-12-16 | 성공 — 1분 28초, 도구 24회(Read 20, Glob 3, Write 1) |
| Claude Code + Opus 5 | 초안 | 2026-12-17 | 성공 — 쪽수·변환 확인용 초안. 제출본 아님 |
| opencode 2.6.1 + solar-pro4 | — | 2026-12-17 17:27 | 실패 — 옛 뼈대. check_numbers 2건(자료 미표기 1, 반올림 1) |
| opencode 2.6.1 + solar-pro4 | 2 | 2026-12-18 01:17 | 실패 — 자리 표시 주석 28개를 지우지 않음 |
| opencode 2.6.1 + solar-pro4 | 3 | 2026-12-18 11:33 | 성공 — 한 줄 자리 표시 형식에서 1회에 전부 치환 |
| opencode 2.6.1 + solar-pro4 | 4 | 2026-12-18 12:06 | 성공 — 자리는 전부 채웠으나 자리 밖 생성 줄 5곳을 고쳤고 주장 4곳이 결과와 반대였다 |
| opencode 2.6.1 + solar-pro4 | 5 | 2026-12-18 13:52 | 성공 — 세 검사 통과, 다만 힌트의 금지 문구를 문장으로 옮긴 곳이 세 군데 남았다 |
| Codex가 호출한 Upstage API + solar-pro4 | 비교 | 2026-12-21 01:41 | 성공 — 생성 줄 362개 전부 일치, 문장 7806자. 제출본 아님 |
| Codex + 미확인 | 비교 | 2026-12-21 01:53 | 성공 — 생성 줄 362개 전부 일치, 문장 4168자. 제출본 아님 |

원자료: `docs/harness_runs.json`. 이 표는 이 보고서의 문장을 쓴 실행 직전까지의 기록이다. pi, feynman 등 다른 하네스는 돌리지 않았고 추측으로 채우지 않았다.

표와 숫자는 하네스가 달라도 같아야 하고, 문장의 길이와 어조는 달라도 된다는 점이 이 표의 핵심이다. 자리 표시가 HTML 주석이던 때는 작성 모델이 그것을 지우지 못해 실패했고, 눈에 보이는 한 줄 형식으로 바꾼 뒤의 회차가 한 번에 통과했다. 그 변화는 표에서 한 줄 형식을 처음 써서 처음 성공한 회차로 읽을 수 있다. 서로 다른 하네스로 채운 결과물 2개를 뼈대와 한 줄씩 대조한 결과, 생성 줄 362개가 모두 같았고 문장 길이만 달랐다(Codex가 호출한 Upstage API 7,806자, Codex 4,168자). 대조는 `compare_writers.py`가 했다.

## 부록 A. 실행 명령

경로 탐색 (집 노트북 WSL, conda `aizynth-env`):

```bash
aizynthcli --config ~/aizynth_data/config.yml --smiles "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1"
```

원본 출력은 `imatinib/raw/`에 그대로 두었다.

보고서 생성 (저장소 최상위에서, SMILES는 위와 같다):

```bash
python3 -W ignore skills/synthesis-route-report/scripts/run_pipeline.py \
  --smiles "<위 SMILES>" --name "이마티닙" --out runs/imatinib --measured imatinib
```

이 실행의 소요 시간: 47.2 초. 조건·수율 모형의 호출 경로와 체크포인트는 `SKILL.md`의 3절 표에, 나머지 단계는 `report/README.md`에 있다.

## 부록 B. 참고 문헌

문헌 — Deadman et al., Org. Biomol. Chem. 2013, 11, 1766 · Salvatore et al., Tetrahedron 2001, 57, 7785 · Brown & Bostrom, J. Med. Chem. 2016, 59, 4443 · Zimmermann et al., Bioorg. Med. Chem. Lett. 1997, 7, 187 · Greene & Wuts, Protective Groups in Organic Synthesis, 5th ed.
