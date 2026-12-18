# 이마티닙 합성 경로 예측 보고서

- **대상 물질**: 이마티닙 (C29H31N7O)
- **SMILES**: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`
- **InChIKey**: `KTUFNOKKBVMGRW-UHFFFAOYSA-N`
- **파이프라인 실행 일시**: 2026-12-17T01:12:27Z (표·그림·숫자를 만든 시각)
- **도구 실행 환경**: conda aizynth-env, WSL Ubuntu, CPU — aizynthfinder 4.4.1 등 예측 모델을 실제로 돌린 곳
- **보고서 생성 환경**: Python 3.13.18, Linux-6.18.44-fc-v2771-x86_64-with-glibc2.39 — 표·그림·숫자를 만든 곳
- **문장 작성**: Solar Pro 4, 하네스 opencode 2.6.1 — 2026-12-18 12:06 — `synthesis-route-report` 스킬이 제시한 자리에만 작성
- **표·그림·숫자**: 파이프라인이 생성 (작성 모델이 만들지 않았다)

## 1. 물질 선정 이유

이마티닙은 BCR-ABL 티로신 인산화효소를 선택적으로 억제하는 만성 골수성 백혈병 치료제임. 2-아닐리노피리미딘 골격을 가지며, 이 골격은 SNAr 반응 한 번으로 만들어짐.

![그림 1. 이마티닙의 구조](../runs/imatinib/route_measured/structures/target.png){width=75%}

*그림 1. 이마티닙의 구조*

이마티닙은 피리딘과 피리미딘 고리가 직결된 헤테로방향족 골격 위에 아마이드 곁사슬과 N-메틸피페라진 곁사슬을 함께 가짐. 피리딘 질소가 피리미딘 C2 자리를 활성화하므로 친핵 치환이 촉매 없이 일어남. 피페라진 곁사슬은 방향족 고리와 아마이드 질소를 거쳐 연결됨.

이 분자는 이 과제의 모델로 적합함. 에스터 아민화, SNAr, N-알킬화, 아마이드 커플링, Boc 보호기 탈착처럼 템플릿 플래너가 다루는 주요 반응 종류를 두루 포함함. 동시에 Buchwald–Hartwig 미세조정 수율 모델의 적용범위 밖에 있는 결합도 포함하여, 적용범위 판정의 의미를 시험할 수 있음.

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

경로 탐색은 두 가지로 했다. 주 결과는 **aizynthfinder 4.4.1**를 실제로 돌린 것이고(명령: `aizynthcli --config ~/aizynth_data/config.yml --smiles "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1"`, 재고 `ZINC (aizynthfinder 공개 자료)`), 대조군은 모델 가중치 없이 돌아가는 내장 템플릿 플래너다(`offline-template-planner`, 템플릿 48종, 재고 모형 `surrogate-heuristic`, 최대 깊이 7, 확장 6408회).

SynthEx는 코드에 Gemini 클라이언트만 있어 Solar Pro 4로 직접 실행할 수 없었음. 어댑터가 없어 목표 분자에 대한 경로 탐색을 수행하지 못했고, 그 결과 합성 경로 절의 주 경로와 대조 경로는 AiZynthFinder 실측과 내장 템플릿 플래너만으로 구성했음. SynthEx가 제공했을 수 있는 대안적 절단 전략이나 긴 경로에 대한 탐색은 이 보고서에 포함되지 않았음.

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

AiZynthFinder가 찾은 상위 경로는 state score 0.994로 탐색 공간에서 거의 최선임. 전구체가 3종이고 모두 재고 모형에 들어 있어 실제 구매 가능한 출발물질로 이어짐. 두 단계만으로 목표 골격의 핵심 결합을 완성할 수 있어, 경로 길이 측면에서도 유리함.

### 3.1 경로 1 — 2단계 (AiZynthFinder 실측)

이 경로는 2단계로 구성되어 있으며, 먼저 에스터 아민화로 아마이드 곁사슬을 만들고 이어서 SNAr로 2-아닐리노피리미딘 골격을 세움. 골격 형성 단계가 더 나중에 오므로, 아마이드와 피페라진 곁사슬을 먼저 갖춘 조각에 피리미딘 고리를 붙일 수 있음.

![그림 2. 경로 1의 역합성 트리](../runs/imatinib/route_measured/schemes/route_tree.png){width=88%}

*그림 2. 경로 1의 역합성 트리. 목표 분자가 위, 전구체가 아래이며 화살표 옆에 반응과 조건을 적었다. 수율은 모델이 값을 낸 단계에만 적히고, 적용범위 밖인 단계는 '예측하지 못함'으로 표시된다*

**출발물질 3종**: `COC(=O)c1ccc(CN2CCN(C)CC2)cc1`, `Cc1ccc(N)cc1N`, `Clc1nccc(-c2cccnc2)n1`

![그림 3. 경로 1의 출발물질](../runs/imatinib/route_measured/structures/starting_materials.png){width=88%}

*그림 3. 경로 1의 출발물질*

| 단계 | 반응 | 반응군 | 확장 정책 확률 | AiZynth 자체 분류 |
|---|---|---|---|---|
| 1 | 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드) | `aminolysis` | 0.6081 | 0.0 Unrecognized |
| 2 | 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘) | `snar` | 0.0006 | 0.0 Unrecognized |

반응군 열은 이 스킬이 변환을 읽고 붙인 분류다. AiZynthFinder의 자체 분류기는 두 단계 모두 `0.0 Unrecognized`를 돌려주었으므로, 반응군 이름을 AiZynthFinder가 말한 것처럼 적지 않는다.

각 단계의 반응 SMILES는 실행 결과물의 `results.json`에 있다.

#### 단계 1: 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)

![그림 4. 경로 1 단계 1. 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)](../runs/imatinib/route_measured/schemes/step_01.png){width=88%}

*그림 4. 경로 1 단계 1. 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)*

- 화학적 근거: 메틸 에스터와 아릴 아민이 아마이드로 합쳐진다. 전형적인 에스터 아민화이다.
- 문헌: Deadman et al., Org. Biomol. Chem. 2013, 11, 1766

아릴 아민의 질소가 메틸 에스터의 카보닐 탄소를 공격하고, 메톡사이드가 떨어져 나가면서 아마이드 결합이 생김. 이 한 단계로 4-(메틸피페라진-1-일메틸)벤조산의 메틸 에스터와 아닐린이 4-(N-메틸피페라진-1-일메틸)-N-페닐벤즈아마이드로 바뀜. 에스터 아민화는 카복실산을 먼저 활성화하지 않고 에스터를 직접 쓰는 방식이라 별도 커플링 시약이 필요 없음.

#### 단계 2: 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)

![그림 5. 경로 1 단계 2. 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)](../runs/imatinib/route_measured/schemes/step_02.png){width=88%}

*그림 5. 경로 1 단계 2. 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)*

- 화학적 근거: 2-클로로피리미딘의 2번 자리는 고리 질소 두 개로 활성화되어 있어 팔라듐 없이도 아릴아민이 치환한다.
- 문헌: Deadman et al., Org. Biomol. Chem. 2013, 11, 1766

아닐린의 질소가 2-클로로피리미딘의 C2 탄소를 공격하고, 염화 이온이 떨어져 나가며 2-아닐리노피리미딘 결합이 생김. 피리미딘 고리의 두 질소가 C2 자리를 전자적으로 활성화하므로, 이 치환은 팔라듐 촉매 없이 진행됨. 이 한 단계로 4-(N-메틸피페라진-1-일메틸)-N-페닐벤즈아마이드와 2-클로로-4-(피리딘-3-일)피리미딘이 이마티닙으로 이어짐.

### 3.2 경로 2 — 3단계 (내장 템플릿 플래너)

경로 2는 3단계로, 먼저 N-알킬화로 피페라진 곁사슬을 붙이고, 아마이드 커플링으로 곁사슬을 연결한 뒤, 마지막으로 SNAr로 피리미딘 골격을 세움. 경로 1과 달리 골격 형성(SNAr)이 가장 마지막 단계임.

![그림 6. 경로 2의 역합성 트리](../runs/imatinib/route_2/schemes/route_tree.png){width=88%}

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

N-알킬화 단계에서는 N-메틸피페라진의 질소가 4-브로모메틸벤조산의 브로민화된 탄소를 공격해 N-C 곁사슬을 만듦. 아마이드 커플링 단계에서는 벤조산의 카복실기가 아닐린의 질소와 HATU/DIPEA 조건에서 아마이드 결합을 형성함. SNAr 단계에서는 아닐린 질소가 2-클로로-4-(피리딘-3-일)피리미딘의 C2를 치환해 목표 골격을 완성함. 세 단계 모두 의약화학에서 자주 쓰이는 절단이며, 경로가 짧고 출발물질이 네 종임.

### 3.3 경로 3 — 4단계 (내장 템플릿 플래너)

경로 3은 4단계로, N-알킬화와 아마이드 커플링으로 곁사슬을 만든 뒤 Boc 보호기를 둘렀다가 SNAr 직전에 떼어내는 순서를 밟음. 아마이드 커플링 전에 아민을 Boc으로 보호해 선택성을 확보하려는 전략임.

![그림 7. 경로 3의 역합성 트리](../runs/imatinib/route_3/schemes/route_tree.png){width=88%}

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

처음 두 단계는 경로 2와 같음. N-알킬화로 피페라진 곁사슬을 붙이고, 아마이드 커플링으로 아닐린과 벤조산을 연결함. 그다음 TFA/DCM 조건에서 Boc 보호기를 떼어내 자유 아닐린을 드러내고, 마지막으로 SNAr로 피리미딘 고리를 붙임. 보호기 단계가 하나 늘어나 총 4단계이고 출발물질은 네 종임. Boc을 쓰는 이유는 아닐린이 두 곳에 있을 때 한쪽만 선택적으로 커플링하기 위함임.

### 3.N 경로 비교

| 경로 | 단계 수 | 탐색 근거 | 전체 수율 | 출발물질 수 |
|---|---|---|---|---|
| 1 | 2 | AiZynthFinder 실측 | 내지 않음 | 3 |
| 2 | 3 | 내장 템플릿 플래너 (평균 신뢰도 0.833) | 내지 않음 | 4 |
| 3 | 4 | 내장 템플릿 플래너 (평균 신뢰도 0.86) | 내지 않음 | 4 |

전체 수율 열이 비어 있는 경로는 단계 전부 또는 일부가 수율 모델의 적용범위 밖이라 모델 수율이 없는 경우다. 반응군 전형값을 곱해 채우지 않았다.

경로 1을 추천함. 단계가 2개뿐이고 출발물질이 3종이며, 전구체가 모두 재고 모형에 들어 있어 접근성이 좋음. 탐색 근거는 AiZynthFinder 실측이고 state score도 0.994로 높음. 경로 2와 3은 단계 수가 더 많고, 수율 모델의 적용범위 안에서는 모델 수율을 비교할 수 없으므로 수율로는 우위를 따질 수 없음. 공정 위험 측면에서는 경로 1의 SNAr가 팔라듐 촉매를 쓰지 않아 금속 잔류 문제가 적고, 에스터 아민화도 별도 커플링 시약이 필요 없음.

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

![그림 8. 경로 1의 단계별 조건 추천 비교](../runs/imatinib/figures/condition_agreement_route1.png){width=88%}

*그림 8. 경로 1의 단계별 조건 추천 비교. 왼쪽 ASKCOS context_recommender, 오른쪽 Parrot, 각각 상위 3건이고 선은 두 모형이 공유하는 성분을 잇는다. ASKCOS는 시약·촉매·염기를 내지 않는다. Parrot는 촉매를 내지 않는다. 단계 1, 단계 2에서는 두 모형의 1순위가 성분을 하나도 공유하지 않는다. 같은 반응의 조건을 다르게 고른 것이 아니라 서로 다른 반응을 제안한 것이다. 학습 자료가 다르기 때문이다(ASKCOS는 Reaxys 계열, Parrot은 USPTO). 어느 쪽이 맞는지는 이 그림이 말하지 못하므로 한쪽으로 합치지 않고 둘 다 싣는다.*

경로 1의 두 단계 모두에서 ASKCOS와 Parrot의 1순위는 성분을 하나도 공유하지 않았음. 단계 1에서 ASKCOS는 메탄올 또는 THF를 용매로 제안하고 Parrot은 트라이메틸알루미늄과 톨루엔을 제안함. 단계 2에서 ASKCOS는 알코올계 용매를, Parrot은 DIPEA/DMF나 p-톨루엔설폰산/1,4-다이옥세인을 제안함. 두 모형이 다른 반응을 기준으로 학습했기 때문임. ASKCOS는 Reaxys 계열 자료에서 조건을 뽑고, Parrot은 USPTO 특허를 학습했음. 따라서 어느 1순위가 더 맞는지는 이 그림과 표만으로 단정할 수 없으며, 두 모형의 제안을 나란히 적고 기질 경고와 함께 검토해야 함. 단계 1의 기질 경고는 자유 카복실산이 염기를 소모하고 Pd를 중독시킬 수 있다는 점이며, 실제 출발물질에 자유 카복실산이 있으면 아마이드 커플링 전에 이를 보호하거나 에스터 형태로 유지해야 함. 단계 2의 기질 경고는 자유 아닐린 NH2가 아마이드화에서 경쟁하거나 Pd에 배위할 수 있다는 점이므로, 아마이드 커플링이 먼저 오는 경로에서는 아닐린을 나중에 드러내는 순서가 유리함.

## 5. 산출율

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

경로 1의 두 단계는 Buchwald–Hartwig HTE 미세조정 수율 모델의 적용범위 밖임. 단계 1은 에스터 아민화로, 모델이 학습한 아릴 할라이드와 N-H 아민의 C–N 커플링과 반응 종류가 다름. 단계 2는 SNAr로, 할라이드와 리간드 구성이 학습 그리드와 다르고 촉매가 없는 반응이므로 성분 구성 검사를 통과하지 못함. 따라서 두 단계 모두 모델 수율을 내지 않았고, 그 결과 전체 수율도 계산하지 않았음. 문헌에 보고된 84 % 수율은 같은 C–N 결합이지만 팔라듐 촉매 Buchwald–Hartwig 조건에서의 값이므로, 촉매 없는 SNAr로 진행하는 이 경로와 직접 비교할 수 없음. 출발물질이나 이탈기가 다르면 같은 반응 종류라도 수율을 그대로 옮겨 쓸 수 없음.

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

![그림 9. 경로 1의 단계별 적용범위 판정](../runs/imatinib/figures/applicability_route1.png){width=82%}

*그림 9. 경로 1의 단계별 적용범위 판정. 2단계 중 0단계가 적용범위 안이다. 판정은 두 조건을 모두 만족해야 통과한다. 하나는 입력 성분 구성(할라이드·아민·촉매·리간드·염기·첨가제)이 학습 그리드 어휘에 있을 것, 다른 하나는 학습 반응과의 최대 DRFP Tanimoto 유사도가 0.40 이상일 것이다. 막대는 유사도만 보여주므로 판정 결과는 각 막대 위에 따로 적었다. 근거: Buchwald-Hartwig HTE (Dreher & Doyle) 학습 그리드 어휘와 `models/drfp_bh_domain.json`.*

적용범위 판정은 반응 종류가 같아도 성분 구성이 다르면 통과하지 못함. 단계 1은 반응 종류가 에스터 아민화라 Buchwald–Hartwig 학습 반응과 아예 달라 성분 구성 검사에서 불일치 2개가 났고, 최대 Tanimoto 유사도도 0.085로 기준치 0.40에 못 미침. 단계 2는 방향족 친핵 치환으로, 할라이드와 리간드 구성이 학습 그리드에 없고 Tanimoto 유사도도 0.06에 불과함. 따라서 두 단계 모두 모델이 숫자를 내더라도 그 값을 수율로 읽을 수 없음. 이 때문에 전체 수율을 계산하지 않았고, 반응군 전형값조차 값마다 서지를 달 수 없어 본문에 옮기지 않았음.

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

경로 2의 세 단계 모두 Buchwald–Hartwig HTE 미세조정 수율 모델의 적용범위 밖임. N-알킬화는 알킬 할라이드와 아민의 반응으로, 모델이 학습한 아릴 할라이드 기반 C–N 커플링과 성분 구성이 다름. 아마이드 커플링도 산과 아민의 축합이라 학습 그리드와 맞지 않음. SNAr는 촉매 없는 친핵 치환으로, 리간드와 촉매 성분이 학습 자료에 없어 성분 구성 검사를 통과하지 못함. 따라서 세 단계 모두 모델 수율이 없고, 전체 수율도 계산하지 않았음. 반응 종류가 달라도 성분 구성이 학습 어휘에 없고 유사도가 낮으면, 그 반응은 수율 모델로 예측할 수 없다는 뜻임.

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

경로 3의 네 단계도 모두 적용범위 밖임. 앞선 두 경로에서 이미 적용범위 밖으로 판정된 N-알킬화, 아마이드 커플링, SNAr에 더해, Boc 탈착 단계가 추가되었음. Boc 탈착은 산 처리로 보호기를 떼어내는 반응으로, 수율 모델이 학습한 Buchwald–Hartwig C–N 커플링 격자와 성분 구성이 다름. 따라서 네 단계 모두 모델 수율이 없고, 전체 수율도 계산하지 않았음. 반응 종류가 같아도 성분 구성이 다르면 수율로 읽을 수 없다는 원칙은 이 경로에서도 그대로 적용됨.

## 6. AI 모델의 성능과 한계

### 6.1 모델별 정량 성능

| 모델 | 자료 | split | R² | RMSE | MAE |
|---|---|---|---|---|---|
| DRFP + XGBoost | Buchwald-Hartwig HTE (Dreher & Doyle) | FullCV_01 held-out 1187건 | 0.9492 | 6.216 % | 4.15 % |
| Yield-BERT (rxn_yields) | Buchwald-Hartwig HTE (Dreher & Doyle) | FullCV_01 held-out 1187건 (동일 split) | 0.9483 | 6.27 % | 4.207 % |
| DRFP + RandomForest | AstraZeneca ELN 실험 기록 | held-out | 0.2315 | — | 20.80 % (기준선 26.36 %) |

위 표의 마지막 줄은 **다른 자료**에서 나온 값이다. 앞의 줄들과 나란히 놓고 모델의 우열을 말할 수 없다. HTE 평판 자료는 성분 격자가 고르고 측정이 한 실험실에서 나와 쉽고, ELN 기록은 조건이 제각각이라 어렵다.

![그림 10. 수율 모델의 held-out R². 막대마다 자료와 split을 함께 적었다](../runs/imatinib/figures/model_benchmarks.png){width=78%}

*그림 10. 수율 모델의 held-out R². 막대마다 자료와 split을 함께 적었다. 위 두 막대는 Buchwald-Hartwig HTE 평판 자료(Dreher & Doyle) FullCV_01 held-out 1,187건이고, 아래 막대는 AstraZeneca ELN 실험 기록 held-out이다. 서로 다른 자료이므로 같은 축 위에 있다고 해서 모델의 우열을 뜻하지 않는다. 같은 split에서 DRFP+XGBoost와 Yield-BERT가 각각 0.9492, 0.9483으로 일치한다는 점이, 높은 값이 누출이 아니라 자료 자체의 균질함에서 온다는 근거다.*

![그림 11. Buchwald-Hartwig HTE (Dreher & Doyle) FullCV_01 held-out 1,187건에 대한 측정 수율 대 예측 수율](../runs/imatinib/figures/parity_heldout.png){width=78%}

*그림 11. Buchwald-Hartwig HTE (Dreher & Doyle) FullCV_01 held-out 1,187건에 대한 측정 수율 대 예측 수율. 점선은 완전 일치선이다. DRFP + XGBoost R² 0.9492, Yield-BERT (rxn_yields) R² 0.9483. 두 모델은 서로 독립이지만 같은 split에서 거의 같은 값을 낸다. 이 그림은 모델이 적용범위 안에서는 잘 맞는다는 근거이며, 이마티닙 각 단계가 적용범위 밖이라는 판정과 함께 읽어야 한다. 출처: 이 과제에서 직접 학습·평가한 결과(`models/drfp_bh_metrics.json`, `models/rxn_yields_validation.json`).*

HTE 평판 자료와 ELN 실험 기록 자료는 전혀 다른 자료임. HTE 평판 자료는 성분 격자가 고르고 한 실험실에서 측정해 조건이 균일하므로 DRFP+XGBoost와 Yield-BERT 모두 높은 R²를 낼 수 있었음. 반면 AstraZeneca ELN 기록은 실제 실험실이 제각각이고 반응 조건이 들쭉날쭉해 DRFP+RandomForest의 R²가 0.2315에 그쳤음. 따라서 앞의 두 줄과 셋째 줄을 나란히 놓고 어느 모델이 더 낫다고 말하면 안 됨. 이 차이 자체가 한계 분석의 근거가 됨. 같은 지문과 같은 계열 모델이라도 자료의 균질함이 다르면 성능 숫자가 달라지기 때문임.

### 6.2 실패 사례와 설치 우회

SynthEx는 코드에 Gemini 클라이언트만 있어 Solar Pro 4로 직접 실행할 수 없었음. 어댑터가 없어 목표 분자에 대한 경로 탐색을 수행하지 못했고, 그 결과 합성 경로 절의 주 경로와 대조 경로는 AiZynthFinder 실측과 내장 템플릿 플래너만으로 구성했음. SynthEx가 제공했을 수 있는 대안적 절단 전략이나 긴 경로에 대한 탐색은 이 보고서에 포함되지 않았음. 조건 추천에서 ASKCOSv2 context_recommender는 공식 Docker 스택 대신 WSL conda 환경에 서비스만 올려 사용했음. 필요한 것은 조건 추천 엔드포인트 하나뿐이어서 전체 스택보다 가벼웠음. 이 경로로 이마티닙 2단계의 조건 추천을 실제로 받았고, 원본 출력은 imatinib/raw/askcos_raw.json에 있음. 이 경로에서 확인한 사실은 온도 단위가 켈빈이고 성분 양(amt)에 단위가 없으며 시간과 분위기는 이 모형이 내지 않는다는 점임.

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

![그림 12. 적용범위 안의 같은 반응 1건(실제 수율 73.14 %)을 네 가지 표기로 넣었을 때의 Yield-BERT 예측값](../runs/imatinib/figures/input_sensitivity.png){width=80%}

*그림 12. 적용범위 안의 같은 반응 1건(실제 수율 73.14 %)을 네 가지 표기로 넣었을 때의 Yield-BERT 예측값. 성분 순서만 바꾸면 6.34~6.54 %p 움직이고, Pd 전촉매 원자 표기만 바꾸면 0.33~0.53 %p 움직인다. 출처: references/input_sensitivity.json (공주님 집 노트북 실측). 반응 1건의 결과이므로 평균 효과나 어느 표기가 더 정확한지는 말할 수 없다.*

적용범위 안의 같은 반응 1건을 네 가지 표기로 넣었을 때 Yield-BERT의 예측값은 성분 순서에 따라 6.34~6.54 %p 움직였고, Pd 전촉매의 원자 표기만 바꾸었을 때는 0.33~0.53 %p 움직였음. 성분 순서가 주된 원인이고 원자 표기의 영향은 작다는 뜻임. 두 입력 문자열 모두 203 토큰이고 '>>'가 한 토큰, [UNK]가 0개였으므로 토크나이저 문제는 아님. 이 결과는 반응 1건에서만 확인한 것이므로 평균 효과나 어느 표기가 더 정확한지는 말할 수 없음. 이 보고서가 입력할 때는 학습 때와 같은 generate_buchwald_hartwig_rxns 형식을 유지함.

### 6.4 구조적 한계

내장 템플릿 플래너는 템플릿 라이브러리 48종과 반응군 35종 안에서만 경로를 찾으므로, 그 범위를 벗어나는 골격이나 절단은 만들지 못함. 재고 모형은 실제 카탈로그가 아니라 휴리스틱 대체물이어서, 여기서 샀다고 표시된 출발물질이 실제로 구매 가능한지와 가격은 따로 확인해야 함. 수율 모델은 Buchwald–Hartwig HTE 격자에만 적용범위가 있어, 이마티닙 경로의 에스터 아민화, SNAr, N-알킬화, 아마이드 커플링, Boc 탈착처럼 다른 반응 종류에는 예측할 수 없음. 위치선택성과 입체선택성은 어느 모델도 검사하지 않으며, 보호기 전략도 수율이나 경로 모델이 최적 순서를 제시하지 않음. 조건 추천은 기질 특이적이지 않고 반응 종류 수준의 전형 조건이라, 실제 기질의 치환기나 작용기 충돌을 반영하지 못함.

## 7. 결론

경로 1을 추천함. 단계가 2개뿐이고 출발물질이 3종이며, 전구체가 모두 재고 모형에 들어 있어 접근성이 좋음. 탐색 근거는 AiZynthFinder 실측이고 state score도 0.994로 높음. 경로 2와 3은 단계 수가 더 많고, 수율 모델의 적용범위 안에서는 모델 수율을 비교할 수 없으므로 수율로는 우위를 따질 수 없음. 공정 위험 측면에서는 경로 1의 SNAr가 팔라듐 촉매를 쓰지 않아 금속 잔류 문제가 적고, 에스터 아민화도 별도 커플링 시약이 필요 없음.

실험자는 경로 1을 시도하기 전에 두 가지를 먼저 확인해야 함. 첫째, 출발물질 세 종이 실제로 구매 가능하고 원하는 순도로 구할 수 있는지 확인함. 재고 모형은 실제 카탈로그가 아니므로 가격과 입수 가능성을 따로 봐야 함. 둘째, SNAr 단계의 기질 경고를 확인함. 자유 아닐린 NH2가 있으면 아마이드화에서 경쟁하거나 Pd에 배위할 수 있으므로, 아마이드 결합이 먼저 만들어지는 순서를 유지하는 것이 유리함.

모델 출력 중 그대로 믿어도 되는 부분은 경로 1이 state score 0.994로 높은 점수를 받았고 전구체가 재고 모형에 들어 있다는 점, 그리고 조건 추천 표와 적용범위 판정 결과임. 그러나 조건 추천의 구체적인 순위와 온도는 두 모형이 서로 다른 자료를 학습해 제안이 갈리므로, 어느 쪽을 택할지 문헌과 실험자의 판단이 필요함. 수율은 모든 단계가 적용범위 밖이므로 모델 수율을 믿을 수 없고, 문헌 보고값도 기구가 다르면 직접 비교할 수 없음. 따라서 실제 실험 전에 조건을 문헌에서 확인하고, 필요하면 작은 규모에서 먼저 시험해야 함.

## 8. 추가 분석

### 8.1 EPI Suite 끓는점·녹는점과 반응 온도

![그림 13. 경로 1에 등장하는 화학종 6종의 녹는점·끓는점과 각 단계의 권장 반응온도](../runs/imatinib/figures/temperature_vs_phase_route1.png){width=80%}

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

경로 1의 단계 1 반응온도는 48.0 °C이고, 단계 2 반응온도는 80.0 °C임. 표에 실린 여섯 화학종 모두 EPI Suite v4.11 MPBPWIN으로 직접 조회한 값임. 단계 1의 세 화학종은 녹는점이 반응온도보다 높아 순물질로는 고체지만, 용매에 녹는 조건에서는 이 비교가 제약이 되지 않는 경우가 대부분임. 단계 2의 화학종도 녹는점이 반응온도보다 높거나 비슷하지만, 용액에서 진행되므로 같은 해석이 적용됨. 조회한 끓는점이 500 °C를 넘는 화학종이 셋 있어, 이 값들은 '매우 높다' 이상으로 읽지 않는다. 분해 온도는 어느 방법으로도 추정하지 않았으므로 끓는점 아래에서 안전하다고 단정할 수 없음.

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
| 이마티닙 | 입력만 생성 (MOPAC 미설치) | — | — | — | — | 계산 불가 — N–H 자리만 있음. PM6로 N–H pKa를 내지 않는다 |
| route1_sm1 | 입력만 생성 (MOPAC 미설치) | — | — | — | — | 해당 없음 — 산성 O–H도 N–H도 없음 |
| route1_sm2 | 입력만 생성 (MOPAC 미설치) | — | — | — | — | 계산 불가 — N–H 자리만 있음. PM6로 N–H pKa를 내지 않는다 |
| route1_sm3 | 입력만 생성 (MOPAC 미설치) | — | — | — | — | 해당 없음 — 산성 O–H도 N–H도 없음 |
| route2_sm1 | 입력만 생성 (MOPAC 미설치) | — | — | — | — | 계산 불가 — N–H 자리만 있음. PM6로 N–H pKa를 내지 않는다 |
| route2_sm4 | 입력만 생성 (MOPAC 미설치) | — | — | — | — | O–H 1자리에 대해 PM6 pKa 계산 가능 |
| route3_sm2 | 입력만 생성 (MOPAC 미설치) | — | — | — | — | 계산 불가 — N–H 자리만 있음. PM6로 N–H pKa를 내지 않는다 |

원자료: 실행 결과물의 `summary.csv`

MOPAC은 이 실행에서 설치되지 않아 입력 파일만 만들고 계산은 수행하지 않았음. 따라서 생성열, HOMO, LUMO, 쌍극자, pKa 수치는 이 표에 없음. pKa 판정 열의 뜻은 다음과 같음. PM6의 PKA 키워드는 가장 산성인 수소가 O–H일 때만 pKa를 내므로, N–H 자리만 있는 분자는 '계산 불가'로 적음. 산성 O–H도 N–H도 없는 분자는 '해당 없음'으로 적음. 이마티닙 본체는 O–H가 없고 N–H 자리만 있어 PM6로 pKa를 낼 수 없으므로, 이마티닙 본체의 pKa는 계산 불가임. 이 사실을 그대로 적으며, 수치를 지어내지 않음.

### 8.3 3차원 구조와 반응물 접근성

| 단계 | 역할 | 원자 | 5 Å 내 이웃 | SASA (Å²) | 기준 SASA (Å²) | 상대 노출도 |
|---|---|---|---|---|---|---|
| 2 | 친핵체 | N | 14 | 5.12 | 4.56 | 1.123 |
| 2 | 친전자체 | C | 9 | 6.7 | 6.9 | 0.971 |

원자료: 실행 결과물의 `accessibility.csv`

경로 1 단계 2의 친핵체 질소는 상대 노출도가 1.123으로 0.90 이상이므로 노출된 자리로 읽음. 친전자체 탄소는 상대 노출도가 0.971로, 같은 경계에 걸쳐 있으나 노출 쪽으로 봄. 상대 노출도는 같은 작용기를 가진 기준 분자의 SASA로 나눈 값이므로, 절대 SASA 비율로는 뜻을 말하지 않음. 0.90 이상이면 노출, 0.70 미만이면 가려짐으로 읽는 것이 이 보고서의 기준임. 다만 이 값은 단일 입체배좌 하나만 본 결과이므로, 실제 용액에서의 여러 배좌를 대표한다고 단정할 수 없음.

### 8.4 원자매핑으로 본 단계별 신뢰도

| 단계 | 반응 | 신뢰도 | 결합이 바뀐 원자 |
|---|---|---|---|
| 1 | 에스터 아민화 | 0.8977 | N6 (+7), C7 (+6) |
| 2 | 방향족 친핵 치환 | 0.906 | N25 (+26), C26 (+25) |

`N6 (+7)`은 RXNMapper가 6번으로 매긴 질소가 7번 탄소와 새 결합을 얻었다는 뜻이다.

원자료: 실행 결과물의 `atom_mapping.json`

1단계의 신뢰도는 0.8977이고, 결합한 원자는 N6과 C7임. 2단계의 신뢰도는 0.906이고, 결합한 원자는 N25와 C26임. 두 단계는 서로 다른 아닐린 질소를 사용함. 1단계는 N6이 아마이드 결합을 만들 때 C7과 결합하고, 2단계는 N25가 SNAr에서 C26과 결합함. 신뢰도 숫자는 RXNMapper가 낸 값이며 이 보고서가 보정하지 않았음. 따라서 이 값은 매핑이 그럴듯하다는 정도의 근거로만 읽어야 함.

### 8.5 하네스별 결과물 비교

| 하네스 | 회차 | 실행 시각 | 결과 |
|---|---|---|---|
| opencode + solar-pro4 | 1 | 2026-12-16 | 성공 — 1분 28초, 도구 24회(Read 20, Glob 3, Write 1) |
| Claude Code + Opus 5 | 초안 | 2026-12-17 | 성공 — 쪽수·변환 확인용 초안. 제출본 아님 |
| opencode 2.6.1 + solar-pro4 | — | 2026-12-17 17:27 | 실패 — 옛 뼈대. check_numbers 2건(자료 미표기 1, 반올림 1) |
| opencode 2.6.1 + solar-pro4 | 2 | 2026-12-18 01:17 | 실패 — 자리 표시 주석 28개를 지우지 않음 |
| opencode 2.6.1 + solar-pro4 | 3 | 2026-12-18 11:33 | 성공 — 한 줄 자리 표시 형식에서 1회에 전부 치환 |

원자료: `docs/harness_runs.json`. 이 표는 이 보고서의 문장을 쓴 실행 직전까지의 기록이다. pi, feynman 등 다른 하네스는 돌리지 않았고 추측으로 채우지 않았다.

같은 SKILL.md를 다른 하네스에 물려도 표·그림·숫자는 같아야 하고, 문장의 길이와 어조는 달라도 됨. 2차 실패와 3차 성공의 차이는 자리 표시 형식을 바꾼 데서 왔음. 1차 회차는 한 줄 자리 표시 형식으로 성공을 냈고, 이후 회차에서는 자리 표시 줄을 지우지 못해 실패했음. 표의 숫자를 다시 적지 않으며, 두 문단 이내로 적음.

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

이 실행의 소요 시간: 42.6 초. 조건·수율 모형의 호출 경로와 체크포인트는 `SKILL.md`의 3절 표에, 나머지 단계는 `report/README.md`에 있다.

## 부록 B. 참고 문헌

문헌 — Deadman et al., Org. Biomol. Chem. 2013, 11, 1766 · Salvatore et al., Tetrahedron 2001, 57, 7785 · Brown & Bostrom, J. Med. Chem. 2016, 59, 4443 · Zimmermann et al., Bioorg. Med. Chem. Lett. 1997, 7, 187 · Greene & Wuts, Protective Groups in Organic Synthesis, 5th ed.
