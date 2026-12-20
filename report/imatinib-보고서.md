# 이마티닙 합성 경로 예측 보고서

- **대상 물질**: 이마티닙 (C29H31N7O)
- **SMILES**: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`
- **InChIKey**: `KTUFNOKKBVMGRW-UHFFFAOYSA-N`
- **파이프라인 실행 일시**: 2026-12-19T19:46:37Z (표·그림·숫자를 만든 시각)
- **도구 실행 환경**: conda aizynth-env, WSL Ubuntu, CPU — aizynthfinder 4.4.1 등 예측 모델을 실제로 돌린 곳
- **보고서 생성 환경**: Python 3.13.18, Linux-6.18.44-fc-v3140-x86_64-with-glibc2.39 — 표·그림·숫자를 만든 곳
- **문장 작성**: Solar Pro 4, 하네스 opencode 2.6.1 — 2026-12-21 04:01 — `synthesis-route-report` 스킬이 제시한 자리에만 작성
- **표·그림·숫자**: 파이프라인이 생성 (작성 모델이 만들지 않았다)

## 1. 물질 선정 이유

이마티닙은 BCR-ABL 티로신 인산화효소를 선택적으로 억제하는 만성 골수성 백혈병 치료제임. 2-아닐리노피리미딘 골격을 가지며, 이 골격은 SNAr 반응 한 번으로 만들어짐.

![그림 1. 이마티닙의 구조](../runs/imatinib/route_measured/structures/target.png){width=78%}

*그림 1. 이마티닙의 구조*

구조에서 확인한 사실

- 피리미딘 고리의 C2 자리가 친핵체의 공격을 받는 것은 그 고리 자신의 고리 질소 둘이 C2를 전자가 부족하게 만들기 때문이다. 4번 자리에 붙은 3-피리딜기는 활성화의 주체가 아니다.
- 분자에는 아마이드, 2-아닐리노피리미딘, 3-피리딜, N-메틸피페라진, 톨루엔 고리의 메틸기가 있다.
- 입체중심이 없다.

이마티닙은 피리미딘 코어를 중심으로 아마이드, 아릴아민, 3-피리딜, N-메틸피페라진, 톨루엔 고리 메틸기가 연결된 구조임. 피리미딘 C2가 친핵성 치환의 반응점이며, 고리 질소 둘은 C2의 전자 부족 상태를 만든다. 분자에 입체중심은 없다.

이마티닙은 SNAr, N-알킬화, 아마이드 결합 형성, 에스터 아민화를 한 경로 안에 함께 시험할 수 있어 합성 경로·조건·수율 모델의 적용범위를 넓게 점검하는 데 적합한 표적임. 단계 수가 적고 입체중심이 없어 경로 탐색의 난이도보다 모델별 판정 차이를 드러내기 좋다.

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

 SynthEx는 Gemini 클라이언트만 있고 Solar 어댑터와 Gemini 키가 없어 목표 분자에 적용하지 못했다. 해당 미수행은 `docs/failures.md`에 사유와 함께 기록되었다. SynthEx가 빠지면서 복잡한 표적에 대한 에이전트형 경로 탐색 결과는 보고서에 넣지 못한다.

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

 AiZynthFinder가 찾은 경로는 state score 0.994로 높고, 상위 경로의 전구체는 모두 ZINC 재고에 있는 3종이라 실제 출발물질 접근성이 확보된다. 102종 중 86종이 해결되었고 저장된 상위 트리 8종은 전부 해결이므로, 위 경로는 탐색 결과에서 근거가 충분한 쪽을 골랐다.

### 3.1 경로 1 — 2단계 (AiZynthFinder 실측)

 경로 1은 2단계로, 1단계에서 에스터 아민화로 아마이드 골격을 세우고 2단계에서 2-클로로피리미딘과 아릴아민의 SNAr로 2-아닐리노피리미딘을 완성한다. 출발물질은 3종이며, 마지막 단계에서 표적 골격이 만들어진다.

![그림 2. 경로 1의 역합성 트리](../runs/imatinib/route_measured/schemes/route_tree.png){width=80%}

*그림 2. 경로 1의 역합성 트리. 목표 분자가 위, 전구체가 아래이며 화살표 옆에 반응과 조건을 적었다. 수율은 모델이 값을 낸 단계에만 적히고, 적용범위 밖인 단계는 '예측하지 못함'으로 표시된다*

**출발물질 3종**: `COC(=O)c1ccc(CN2CCN(C)CC2)cc1`, `Cc1ccc(N)cc1N`, `Clc1nccc(-c2cccnc2)n1`


![그림 3. 경로 1의 출발물질](../runs/imatinib/route_measured/structures/starting_materials.png){width=74%}

*그림 3. 경로 1의 출발물질*

| 단계 | 반응 | 반응군 | 확장 정책 확률 | AiZynth 자체 분류 |
|---|---|---|---|---|
| 1 | 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드) | `aminolysis` | 0.6081 | 0.0 Unrecognized |
| 2 | 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘) | `snar` | 0.0006 | 0.0 Unrecognized |

반응군 열은 이 스킬이 변환을 읽고 붙인 분류다. AiZynthFinder의 자체 분류기는 두 단계 모두 `0.0 Unrecognized`를 돌려주었으므로, 반응군 이름을 AiZynthFinder가 말한 것처럼 적지 않는다.

각 단계의 반응 SMILES는 실행 결과물의 `results.json`에 있다.

#### 단계 1: 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)


![그림 4. 경로 1 단계 1. 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)](../runs/imatinib/route_measured/schemes/step_01.png){width=64%}

*그림 4. 경로 1 단계 1. 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)*

- 반응물: 4-메틸벤젠-1,3-다이아민 (`Cc1ccc(N)cc1N`), 메틸 4-[(4-메틸피페라진-1-일)메틸]벤조에이트 (`COC(=O)c1ccc(CN2CCN(C)CC2)cc1`)
- 생성물: N-(3-아미노-4-메틸페닐)-4-[(4-메틸피페라진-1-일)메틸]벤즈아마이드 (`Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`)
- 화학적 근거: 메틸 에스터와 아릴 아민이 아마이드로 합쳐진다. 전형적인 에스터 아민화이다.
- 문헌: Deadman et al., Org. Biomol. Chem. 2013, 11, 1766

 반응물은 4-메틸벤젠-1,3-다이아민과 메틸 4-[(4-메틸피페라진-1-일)메틸]벤조에이트이며, 메틸 에스터와 방향족 1차 아민이 아마이드 결합을 만들어 N-(3-아미노-4-메틸페닐)-4-[(4-메틸피페라진-1-일)메틸]벤즈아마이드를 생성한다. 반응물에는 아민이 둘 있으므로, 경로 탐색과 조건 추천만으로는 어느 아민이 반응하는지 판정하지 않는다. 이 판단의 근거는 8.4절의 원자매핑뿐이다.

#### 단계 2: 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)


![그림 5. 경로 1 단계 2. 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)](../runs/imatinib/route_measured/schemes/step_02.png){width=84%}

*그림 5. 경로 1 단계 2. 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)*

- 반응물: 2-클로로-4-(피리딘-3-일)피리미딘 (`Clc1nccc(-c2cccnc2)n1`), N-(3-아미노-4-메틸페닐)-4-[(4-메틸피페라진-1-일)메틸]벤즈아마이드 (`Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`)
- 생성물: 이마티닙 (`Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`)
- 화학적 근거: 2-클로로피리미딘의 2번 자리는 고리 질소 두 개로 활성화되어 있어 팔라듐 없이도 아릴아민이 치환한다.
- 문헌: Deadman et al., Org. Biomol. Chem. 2013, 11, 1766

 2-클로로-4-(피리딘-3-일)피리미딘의 2번 자리는 피리미딘 고리 질소 두 개로 활성화되어 있어, N-(3-아미노-4-메틸페닐)-4-[(4-메틸피페라진-1-일)메틸]벤즈아마이드의 아닐린 질소가 팔라듐 촉매 없이 치환한다. 그 결과 생성물 이마티닙의 2-아닐리노피리미딘 골격이 완성된다.

### 3.2 경로 2 — 3단계 (내장 템플릿 플래너)

 경로 2는 3단계로, N-알킬화, 아마이드 커플링, 2-클로로피리미딘에 대한 SNAr 순서로 골격을 조립한다. 출발물질은 4종이며, 마지막 단계에서 표적 골격이 완성된다.

![그림 6. 경로 2의 역합성 트리](../runs/imatinib/route_2/schemes/route_tree.png){width=56%}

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

 경로 2의 1단계는 아민과 알킬 할라이드가 N-알킬화되어 벤질 브로마이드 쪽 결합을 만들고, 2단계는 산과 아민이 아마이드 커플링으로 아마이드 결합을 형성하며, 3단계는 2-클로로피리미딘과 아릴아민이 SNAr로 2-아릴아미노피리미딘 골격을 완성한다. 각 단계는 서로 다른 골격 조각을 연결해 표적에 도달한다.

### 3.3 경로 3 — 4단계 (내장 템플릿 플래너)

 경로 3은 4단계로, N-알킬화, 아마이드 커플링, Boc 탈보호, SNAr 순서로 진행한다. 출발물질은 4종이며, 아마이드 커플링 전에 아민을 Boc로 보호하는 단계가 추가된다.

![그림 7. 경로 3의 역합성 트리](../runs/imatinib/route_3/schemes/route_tree.png){width=56%}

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

 경로 3의 1단계는 아민과 알킬 할라이드가 N-알킬화되고, 2단계는 산과 아민이 아마이드 커플링으로 아마이드 결합을 만들며, 3단계는 TFA/DCM 등으로 Boc를 떼어내고, 4단계는 2-클로로피리미딘과 아릴아민이 SNAr로 2-아닐리노피리미딘 골격을 완성한다. 보호기 설치와 탈보호가 들어가 단계 수가 늘어난다.

### 3.N 경로 비교

| 경로 | 단계 수 | 탐색 근거 | 전체 수율 | 출발물질 수 |
|---|---|---|---|---|
| 1 | 2 | AiZynthFinder 실측 | 내지 않음 | 3 |
| 2 | 3 | 내장 템플릿 플래너 (평균 신뢰도 0.833) | 내지 않음 | 4 |
| 3 | 4 | 내장 템플릿 플래너 (평균 신뢰도 0.86) | 내지 않음 | 4 |

전체 수율 열이 비어 있는 경로는 단계 전부 또는 일부가 수율 모델의 적용범위 밖이라 모델 수율이 없는 경우다. 반응군 전형값을 곱해 채우지 않았다.

 경로 1을 추천한다. 단계 수가 2로 가장 적고, 출발물질 3종이 ZINC 재고에 있어 접근성이 확보되며, 탐색 근거는 AiZynthFinder 실측이고 state score 0.994로 높다. 공정 위험 측면에서도 단계 수가 적어 실패 지점이 적다. 다만 수율은 근거에서 빠지는데, 그 까닭은 「모든 단계가 적용범위 밖이라 모델 수율이 없다」이다. 즉 수율을 근거로 경로를 비교할 수는 없다.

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


![그림 8. 경로 1의 단계별 조건 추천 비교](../runs/imatinib/figures/condition_agreement_route1.png){width=78%}

*그림 8. 경로 1의 단계별 조건 추천 비교. 왼쪽 ASKCOS context_recommender, 오른쪽 Parrot, 각각 상위 3건이고 선은 순위에 상관없이 두 모형이 공유하는 성분을 잇는다. 각 단계의 머리말은 1순위끼리 겹치는지를 따로 말한다. ASKCOS는 시약·촉매·염기를 내지 않는다. Parrot는 촉매를 내지 않는다. 단계 1, 단계 2에서는 두 모형의 1순위가 성분을 하나도 공유하지 않는다. 같은 반응의 조건을 다르게 고른 것이 아니라 서로 다른 반응을 제안한 것이다. 학습 자료가 다르기 때문이다(ASKCOS는 Reaxys 계열, Parrot은 USPTO). 어느 쪽이 맞는지는 이 그림이 말하지 못하므로 한쪽으로 합치지 않고 둘 다 싣는다.*

 경로 1의 조건 추천에서 ASKCOS와 Parrot의 1순위는 단계 1과 단계 2 모두 성분을 공유하지 않는다. 이는 두 모형이 같은 반응의 조건을 다르게 고른 것이 아니라 서로 다른 반응 조합을 제안한 것이다. 차이는 학습 자료가 ASKCOS는 Reaxys 계열, Parrot은 USPTO 계열이기에서 온다. 기질 경고는 조건 선택을 직접 제약하는데, 특히 단계 2의 아릴 할라이드는 수소화 조건에서 탈할로겐화될 수 있고, 자유 아닐린 NH2는 아실화와 팔라듐 배위에 경쟁하므로 조건 선정 시 보호나 순서 조절이 필요하다. 두 모형의 우열은 이 결과로 가릴 수 없다.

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

 경로 1의 두 단계는 모두 수율 모델의 적용범위 밖이다. 1단계는 아릴 할라이드와 N-H 아민 C-N 커플링이 아니어서 반응군 구성이 불일치하고, 2단계는 학습 자료의 리간드에 해당하는 성분이 없어 성분 구성 검사를 통과하지 못한다. 따라서 모델 수율이 없고 전체 수율을 내지 않았다. 문헌에 84 %가 보고되어 있으나, 그 반응은 Pd 촉매 Buchwald-Hartwig이고 이 경로는 촉매 없는 SNAr이므로 출발물질과 이탈기, 기구가 달라 직접 비교할 수 없다. 5절 첫 표의 적용범위 안 반응 1건에서는 같은 체크포인트가 수율을 냈고, 이 경로의 단계들은 판정만 내고 수치를 내지 않았다는 점이 두 결과의 대비다.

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


![그림 9. 경로 1의 단계별 적용범위 판정](../runs/imatinib/figures/applicability_route1.png){width=66%}

*그림 9. 경로 1의 단계별 적용범위 판정. 2단계 중 0단계가 적용범위 안이다. 판정은 두 조건을 모두 만족해야 통과한다. 하나는 입력 성분 구성(할라이드·아민·촉매·리간드·염기·첨가제)이 학습 그리드 어휘에 있을 것, 다른 하나는 학습 반응과의 최대 DRFP Tanimoto 유사도가 0.40 이상일 것이다. 막대는 유사도만 보여주므로 판정 결과는 각 막대 위에 따로 적었다. 근거: Buchwald-Hartwig HTE (Dreher & Doyle) 학습 그리드 어휘와 `models/drfp_bh_domain.json`.*

 경로 1은 반응 종류가 Buchwald-Hartwig와 가깝더라도 성분 구성이 학습 그리드와 달라 적용범위 밖이다. 판정 기준인 성분 구성 일치와 Tanimoto 유사도 0.40 이상을 모두 만족하지 못하므로, 모델 수율은 없고 그 사실은 「적용범위 밖이라 모델 수율이 없다」로 쓴다.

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

 경로 2의 세 단계 역시 반응 종류가 비슷하더라도 성분 구성이 학습 그리드 어휘와 맞지 않아 적용범위 밖이다. 성분 구성 검사와 Tanimoto 기준을 함께 통과하지 못하므로, 반응군만 같다는 이유로 수율을 읽을 수 없고 모델 수율이 없다. 이 경로의 단계는 모두 적용범위 **밖**이고 그래서 모델 수율이 **없다**. 그 사실은 「적용범위 밖이라 모델 수율이 없다」로 쓴다.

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

 경로 3의 네 단계도 같은 이유로 적용범위 밖이다. 보호기와 탈보호가 추가된 반응 유형까지 포함해 성분 구성이 학습 공간과 다르며, Tanimoto 유사도도 기준을 넘지 못한다. 따라서 이 경로의 단계는 모두 적용범위 **밖**이고 그래서 모델 수율이 **없다**. 그 사실은 「적용범위 밖이라 모델 수율이 없다」로 쓴다.

## 6. AI 모델의 성능과 한계

### 6.1 모델별 정량 성능

| 모델 | 자료 | split | R² | RMSE | MAE |
|---|---|---|---|---|---|
| DRFP + XGBoost | Buchwald-Hartwig HTE (Dreher & Doyle) | FullCV_01 held-out 1187건 | 0.9492 | 6.216 % | 4.15 % |
| Yield-BERT (rxn_yields) | Buchwald-Hartwig HTE (Dreher & Doyle) | FullCV_01 held-out 1187건 (동일 split) | 0.9483 | 6.27 % | 4.207 % |
| DRFP + RandomForest | AstraZeneca ELN 실험 기록 | held-out | 0.2315 | — | 20.80 % (기준선 26.36 %) |

위 표의 마지막 줄은 **다른 자료**에서 나온 값이다. 앞의 줄들과 나란히 놓고 모델의 우열을 말할 수 없다. HTE 평판 자료는 성분 격자가 고르고 측정이 한 실험실에서 나와 쉽고, ELN 기록은 조건이 제각각이라 어렵다.


![그림 10. 수율 모델의 held-out R². 막대마다 자료와 split을 함께 적었다](../runs/imatinib/figures/model_benchmarks.png){width=56%}

*그림 10. 수율 모델의 held-out R². 막대마다 자료와 split을 함께 적었다. 위 두 막대는 Buchwald-Hartwig HTE 평판 자료(Dreher & Doyle) FullCV_01 held-out 1,187건이고, 아래 막대는 AstraZeneca ELN 실험 기록 held-out이다. 서로 다른 자료이므로 같은 축 위에 있다고 해서 모델의 우열을 뜻하지 않는다. 같은 split에서 DRFP+XGBoost와 Yield-BERT가 각각 0.9492, 0.9483으로 일치한다는 점이, 높은 값이 누출이 아니라 자료 자체의 균질함에서 온다는 근거다.*


![그림 11. Buchwald-Hartwig HTE (Dreher & Doyle) FullCV_01 held-out 1,187건에 대한 측정 수율 대 예측 수율](../runs/imatinib/figures/parity_heldout.png){width=56%}

*그림 11. Buchwald-Hartwig HTE (Dreher & Doyle) FullCV_01 held-out 1,187건에 대한 측정 수율 대 예측 수율. 점선은 완전 일치선이다. DRFP + XGBoost R² 0.9492, Yield-BERT (rxn_yields) R² 0.9483. 두 모델은 서로 독립이지만 같은 split에서 거의 같은 값을 낸다. 이 그림은 모델이 적용범위 안에서는 잘 맞는다는 근거이며, 이마티닙 각 단계가 적용범위 밖이라는 판정과 함께 읽어야 한다. 출처: 이 과제에서 직접 학습·평가한 결과(`models/drfp_bh_metrics.json`, `models/rxn_yields_validation.json`).*

 HTE 평판 자료와 ELN 실험 기록 자료는 같은 지문과 같은 계열 모델로 다루더라도 난이도가 다르다. HTE 평판 자료는 성분 격자가 고르고 한 실험실에서 측정하므로 균질해서 DRFP+XGBoost와 Yield-BERT가 같은 split에서 각각 R² 0.9492, 0.9483으로 높게 나온다. 반면 AstraZeneca ELN 기록은 조건이 제각각이라 DRFP+RandomForest의 R²가 0.2315로 낮다. 서로 다른 자료이므로 이 비교로 말할 수 있는 것은 모델 우열이 아니라 자료의 난이도 차이까지이다.

### 6.2 실패 사례와 설치 우회

 가중치 내려받기 호스트 차단은 zenodo·dropbox·drive에서 일어났고, aizynthfinder 설치 중 numpy 충돌은 pyarrow==18.1.0과 dask==2026.8.0으로 맞추어 풀었다. 내려받은 파일이 HTML이어서 BadGzipFile이 난 사례가 있었고, 적용범위 게이트가 한쪽 모델에만 걸려 있던 버그는 조항별 판정을 다시 확인해 바로잡았다. SynthEx는 Gemini 클라이언트만 있고 Solar 어댑터와 Gemini 키가 없어 목표 분자에 돌리지 못했으며, 그 사유는 이 절에서 한 번만 쓴다. 이러한 실패는 `docs/failures.md`에 기록과 함께 남아 있다.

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


![그림 12. 적용범위 안의 같은 반응 1건(실제 수율 73.14 %)을 네 가지 표기로 넣었을 때의 Yield-BERT 예측값](../runs/imatinib/figures/input_sensitivity.png){width=58%}

*그림 12. 적용범위 안의 같은 반응 1건(실제 수율 73.14 %)을 네 가지 표기로 넣었을 때의 Yield-BERT 예측값. 성분 순서만 바꾸면 6.34~6.54 %p 움직이고, Pd 전촉매 원자 표기만 바꾸면 0.33~0.53 %p 움직인다. 출처: references/input_sensitivity.json (공주님 집 노트북 실측). 반응 1건의 결과이므로 평균 효과나 어느 표기가 더 정확한지는 말할 수 없다.*

 적용범위 안의 같은 반응 1건에 같은 체크포인트를 쓰더라도 입력 문자열을 어떻게 적느냐에 따라 Yield-BERT 예측값이 움직인다. 성분은 순서는 6.34~6.54 %p, Pd 전촉매 원자 표기는 0.33~0.53 %p로, 주원인은 성분 순서이고 원자 표기 영향은 작다. 두 입력 문자열 모두 203 토큰, '>>' 한 토큰, [UNK] 0개여서 토크나이저 문제는 아니다. 반응은 한 건이므로 결론은 「표기에 민감하다」까지이다.

### 6.4 구조적 한계

 템플릿 기반 탐색은 라이브러리에 있는 반응으로만 경로를 만들 수 있으므로, 템플릿 48종에 없는 골격 변환이 필요한 분자에서는 경로를 찾지 못한다. 파클리탁셀에서는 8원자 고리와 입체중심 11개를 제어하는 절단이 템플릿에 없어 경로 탐색이 실패했다. 재고 모형은 실제 카탈로그가 아니라 휴리스틱 대체 모형이므로, 출발물질 접근성이 실제 구매 가능성과 같다고 읽으면 안 된다. 수율 모델은 Buchwald-Hartwig HTE 격자 안으로 적용범위가 좁아, 이 보고서의 이마티닙 단계들은 모두 적용범위 밖이라 수율을 내지 못한다. 위치선택성·입체선택성과 보호기 전략은 어떤 모델도 검사하지 않으므로, 경로가 나와도 그 선택 문제는 남아 있다. 조건 추천은 기질 특이적이지 않고 반응 종류 수준에서 제안하므로, 특정 기질에 맞는 조건을 따로 확인해야 한다.

## 7. 결론

 경로 1을 추천한다. 근거는 단계 수 2, 출발물질 3종이 ZINC 재고에 있어 접근성 확보가 가능하고, 탐색 근거는 AiZynthFinder 실측에 state score 0.994라는 점이다. 수율이 근거에서 빠지는 까닭은 「모든 단계가 적용범위 밖이라 모델 수율이 없다」이기 때문이며, 따라서 수율 숫자로 경로를 비교하지 않는다.

 실험자는 경로 1을 택하더라도, 단계 1의 아민이 둘이어서 어느 아민이 반응하는지 경로 탐색과 조건 추천만으로는 판정되지 않는다는 점을 먼저 확인해야 한다. 그 판단은 8.4절의 원자매핑 결과를 봐야 한다. 단계 2는 문헌 수율이 84 %로 보고되어 있으나 Pd 촉매 Buchwald-Hartwig 기준이며, 이 경로는 촉매 없는 SNAr이므로 기구 차이를 확인한 뒤 조건을 맞춰야 한다. ASKCOS와 Parrot의 조건 추천은 1순위가 성분을 공유하지 않으므로 한쪽을 그대로 믿기보다 기질 경고와 함께 검토해야 한다.

 모델 출력 중 그대로 믿어도 되는 부분은 경로와 각 단계의 반응 종류, 조건 추천의 성분 구성, 적용범위 판정 결과까지이다. 문헌 확인이 필요한 부분은 실제 수율, 어느 아민이 반응하는지, 조건 추천의 1순위가 어느 쪽인지, SNAr 단계의 문헌 수율과의 기구 차이이다. 수율 모델 수치는 적용범위 밖이라 보고서에 쓰지 않았고, 반응군 전형값은 문헌 전형값으로만 참고한다.

## 8. 추가 분석

### 8.1 EPI Suite 끓는점·녹는점과 반응 온도


![그림 13. 경로 1에 등장하는 화학종 6종의 녹는점·끓는점과 각 단계의 권장 반응온도](../runs/imatinib/figures/temperature_vs_phase_route1.png){width=64%}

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

 단계 1은 화학종 3종 모두 녹는점이 반응온도 48.0 °C보다 높아 고체이며, 끓는점은 각각 270.43 °C, 341.04 °C, 537.93 °C로 반응온도보다 훨씬 높아 날아갈 위험은 낮다. 단계 2도 화학종 3종 모두 녹는점이 반응온도 80.0 °C보다 높아 고체이며, 끓는점은 317.56 °C, 537.93 °C, 715.75 °C로 역시 높다. 모든 행은 EPI Suite v4.11 MPBPWIN 직접 조회값이다. 다만 이는 순물질 기준이고 용매에 녹는 것은 계산에 넣지 않았으므로, 용액 반응에서는 문제가 되지 않는 경우가 대부분이다.

### 8.2 MOPAC 양자 계산

**방법 검증 — 실제로 실행한 MOPAC v23.2.5 계산**

키워드: `PM6 PKA BONDS CHARGE=0 (수용액 보정이 필요한 경우 EPS=78.4 추가)` · 실행: 학교 PC (WSL), 2026-09-30 · 원본 출력: `MOPAC_7_structures/pka_pm6/`

| 분자 | 자리 | pKa | 결과 종류 | 방법 |
|---|---|---|---|---|
| 아스피린 | 카복실산 O–H (원자 21) | 3.752 | MOPAC 계산값 | PM6 PKA BONDS CHARGE=0 |
| 아세트아미노펜 | 페놀 O–H (원자 20) | 9.416 | MOPAC 계산값 | PM6 PKA BONDS CHARGE=0 |
| 벤조카인 | 아민의 짝산 (N 자리) | 0.133 | 탐색적 추정 — 신뢰할 수 없음 | PM6 EPS=78.4, 아닐린(pKa 4.60) 기준 상대 엔탈피 순환 |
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


![그림 14. MOPAC v23.2.5 PM6로 계산한 HOMO·LUMO와 그 간격](../runs/imatinib/figures/mopac_frontier.png){width=68%}

*그림 14. MOPAC v23.2.5 PM6로 계산한 HOMO·LUMO와 그 간격. 목표 분자와 세 경로의 출발물질을 같은 키워드(`PM6 EF PRECISE GNORM=0.1 CHARGE={charge} SINGLET`)로 계산했다. 간격이 가장 좁은 것은 이마티닙(7.74 eV)다. 값은 단일 구조의 PM6 계산이며 용매 효과를 넣지 않았다. 출처: 실행 결과물의 `mopac/summary.json`.*

원자료: 실행 결과물의 `summary.csv`

 pKa 판정 열은 PM6 PKA가 가장 산성인 수소가 O–H일 때만 값을 내는 규칙을 따른다. 그래서 N–H 자리만 있는 구조는 '계산 불가', 산성 O–H도 N–H도 없는 구조는 '해당 없음'이다. 이마티닙 본체는 O–H가 없어 pKa를 내지 않는다. 생성열과 HOMO·LUMO 간격은 단일 구조 PM6 계산이며 용매 효과를 넣지 않았다는 한계가 있다. 그림에서 간격이 가장 좁은 것은 이마티닙(7.74 eV)인데, 이는 HOMO가 높고 LUMO가 높아 간격이 좁아진 결과이며, 용매 보정이 없으므로 절대 반응성 결론으로 바로 읽지 않는다.

### 8.3 3차원 구조와 반응물 접근성

| 단계 | 역할 | 원자 | 5 Å 내 이웃 | SASA (Å²) | 기준 SASA (Å²) | 상대 노출도 |
|---|---|---|---|---|---|---|
| 2 | 친핵체 | N | 14 | 5.12 | 4.56 | 1.123 |
| 2 | 친전자체 | C | 9 | 6.7 | 6.9 | 0.971 |


![그림 15. 상대 노출도 지표의 대조군](../runs/imatinib/figures/accessibility_controls.png){width=60%}

*그림 15. 상대 노출도 지표의 대조군. 아닐린을 기준(1.000)으로 ortho 치환기를 키우며 같은 방법으로 계산했다. 메틸과 아이소프로필에서는 값이 거의 움직이지 않고 2,6-다이-tert-뷰틸아닐린에서야 0.673로 떨어진다. 그러므로 8.3절의 '노출됨'은 '입체적으로 전혀 문제가 없다'가 아니라 'tert-뷰틸급 장애는 없다'로 읽어야 한다. 출처: references/accessibility_validation.json (ETKDGv3 고정 시드 + MMFF, 단일 입체배좌, rdFreeSASA).*


![그림 16. BIOVIA Discovery Studio Visualizer v25.1.0.24284로 연 `route1_step2_nucleophile.sdf`의 입체배좌](../runs/imatinib/figures/trimmed_dsv_route1_step2_nucleophile_N6.png){width=52%}

*그림 16. BIOVIA Discovery Studio Visualizer v25.1.0.24284로 연 `route1_step2_nucleophile.sdf`의 입체배좌. 경로 1 2단계 친핵체이고, 표시한 원자는 N6이며 SASA 5.12 Å², 상대 노출도 1.123이다. 표시 방식: 분자 전체를 CPK(공간채움)로 표시하고 노란색 단색으로 칠한 뒤, 반응점 질소 N6만 초록색으로 구분했다. 초록색 질소가 2단계에서 피리미딘 C2를 공격하는 아닐린 질소이고, 분자 표면에 드러나 있다. 8.3절 표의 SASA를 잰 파일과 같은 파일이므로 표의 숫자와 같은 구조다. 출처: 직접 캡처, 선언은 `extra/dsv_captures.json`.*


![그림 17. BIOVIA Discovery Studio Visualizer v25.1.0.24284로 연 `route1_step2_electrophile.sdf`의 입체배좌](../runs/imatinib/figures/trimmed_dsv_route1_step2_electrophile_C2.png){width=52%}

*그림 17. BIOVIA Discovery Studio Visualizer v25.1.0.24284로 연 `route1_step2_electrophile.sdf`의 입체배좌. 경로 1 2단계 친전자체이고, 표시한 원자는 C2이며 SASA 6.7 Å², 상대 노출도 0.971이다. 표시 방식: 분자 전체를 CPK(공간채움)로 표시하고 원소별 색을 유지한 채, 반응점 탄소 C2만 자홍색으로 구분했다. 자홍색 C2가 2단계 SNAr에서 치환되는 탄소이고, 바로 옆 초록색이 이탈기 염소, 양옆 파란색이 피리미딘 고리 질소다. 8.3절 표의 SASA를 잰 파일과 같은 파일이므로 표의 숫자와 같은 구조다. 출처: 직접 캡처, 선언은 `extra/dsv_captures.json`.*

원자료: 실행 결과물의 `accessibility.csv`

 상대 노출도는 같은 작용기를 가진 기준 분자의 SASA로 나눈 값이며, 0.90 이상이면 노출, 0.70 미만이면 가려짐으로 읽는다. 이 표의 2단계 친전자체 탄소 C2는 상대 노출도 0.971로 노출, 친핵체 질소 N6은 1.123으로 노출이다. 다만 이는 단일 입체배좌 하나만 본 결과라는 한계가 있다. 대조군 결과(아닐린, 2,6-다이메틸아닐린, 다이-tert-뷰틸 계열)는 references/accessibility_validation.json에 있으며, tert-뷰틸급 치환에서야 노출도가 떨어지므로 이 지표의 '노출'은 입체 장애가 전혀 없다는 뜻이 아니라 tert-뷰틸급 장애는 없다는 뜻으로 읽는다. 그림 16의 N6와 그림 17의 C2는 표의 SASA를 잰 입체배좌와 같은 파일이므로, 화면에서 드러나는 구조와 표의 상대 노출도가 맞물린다.

### 8.4 원자매핑으로 본 단계별 신뢰도

| 단계 | 반응 | 신뢰도 | 결합이 바뀐 원자 |
|---|---|---|---|
| 1 | 에스터 아민화 | 0.8977 | N6 (+7), C7 (+6) |
| 2 | 방향족 친핵 치환 | 0.906 | N25 (+26), C26 (+25) |

`N6 (+7)`은 RXNMapper가 6번으로 매긴 질소가 7번 탄소와 새 결합을 얻었다는 뜻이다.

원자료: 실행 결과물의 `atom_mapping.json`

 원자매핑 표는 RXNMapper가 결합한 원자 번호를 바꾼 결과를 보여준다. N6 (+7)은 6번 질소가 7번 탄소와 새 결합을 만들었다는 뜻이고, C7 (+6)은 7번 탄소가 6번 질소와 결합이 바뀌었다는 뜻이다. 신뢰도는 모델이 낸 값이며 이 보고서가 보정하지 않았다. 1단계와 2단계는 서로 다른 아닐린 질소를 쓴다. 1단계에서는 N6이 반응해 아마이드 쪽 결합이 바뀌고, 2단계에서는 N25가 피리미딘 C26과 결합해 2-아릴아미노피리미딘 골격이 만들어진다. 이 차이가 경로 1의 단계 1에서 아민 둘 중 어느 것이 반응하는지에 대한 유일한 근거이다.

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
| opencode 2.6.1 + solar-pro4 | 6 | 2026-12-20 09:30 | 성공 — 세 검사 통과, 다만 8.1절의 한글 수사와 8.3절의 조사가 표와 어긋났다 |
| Codex가 호출한 Upstage API + solar-pro4 | 비교 | 2026-12-21 01:41 | 성공 — 생성 줄 362개 전부 일치, 문장 7806자. 제출본 아님 |
| Codex + 미확인 | 비교 | 2026-12-21 01:53 | 성공 — 생성 줄 362개 전부 일치, 문장 4168자. 제출본 아님 |

원자료: `docs/harness_runs.json`. 이 표는 이 보고서의 문장을 쓴 실행 직전까지의 기록이다. pi, feynman 등 다른 하네스는 돌리지 않았고 추측으로 채우지 않았다.

 표와 숫자는 하네스가 달라도 같아야 하고 문장의 길이와 어조는 달라도 된다는 점이 이 표의 핵심이다. 자리 표시가 HTML 주석이던 때에는 작성 모델이 그것을 지우지 못해 실패했고, 눈에 보이는 한 줄 형식으로 바꾼 뒤의 회차가 한 번에 통과했다. 한 줄 형식을 처음 쓴 회차는 그 뒤에 처음 성공한 회차이다. 서로 다른 하네스로 채운 결과물 2개를 뼈대와 한 줄씩 대조한 결과도 생성 줄 362개가 모두 같았고 문장 길이만 달랐다(Codex가 호출한 Upstage API 7,806자, Codex 4,168자). 대조는 `compare_writers.py`가 했다.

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
