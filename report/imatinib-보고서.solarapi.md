# 이마티닙 합성 경로 예측 보고서

- **대상 물질**: 이마티닙 (C29H31N7O)
- **SMILES**: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`
- **InChIKey**: `KTUFNOKKBVMGRW-UHFFFAOYSA-N`
- **파이프라인 실행 일시**: 2026-12-19T19:46:37Z (표·그림·숫자를 만든 시각)
- **도구 실행 환경**: conda aizynth-env, WSL Ubuntu, CPU — aizynthfinder 4.4.1 등 예측 모델을 실제로 돌린 곳
- **보고서 생성 환경**: Python 3.13.18, Linux-6.18.44-fc-v3140-x86_64-with-glibc2.39 — 표·그림·숫자를 만든 곳
- **문장 작성**: 초안 (Claude) — Solar Pro 4 재생성 전 — `synthesis-route-report` 스킬
  - 제출본의 문장은 Solar Pro 4가 `scripts/solar_write.py`로 다시 생성해야 한다. 이 판의 문장은 아직 그 단계를 거치지 않았다.
- **표·그림·숫자**: 파이프라인이 생성 (작성 모델이 만들지 않았다)

## 1. 물질 선정 이유

이마티닙은 BCR-ABL 티로신 인산화효소를 선택적으로 억제하는 만성 골수성 백혈병 표적 치료제임. 2-아닐리노피리미딘 골격을 가지며, 경구와 혈뇌장벽 투과가 가능하도록 설계된 저분자 키나아제 억제제이다. 이마티닙은 이마티닙 메실레이트염으로 시판되며, 필라델피아 염색체 양성 급성 림프모구 백혈병에도 적응이 확장되어 사용된다.

![그림 1. 이마티닙의 구조](../runs/imatinib/route_measured/structures/target.png){width=80%}

*그림 1. 이마티닙의 구조*

구조에서 확인한 사실

- 피리미딘 고리의 C2 자리가 친핵체의 공격을 받는 것은 그 고리 자신의 고리 질소 둘이 C2를 전자가 부족하게 만들기 때문이다. 4번 자리에 붙은 3-피리딜기는 활성화의 주체가 아니다.
- 분자에는 아마이드, 2-아닐리노피리미딘, 3-피리딜, N-메틸피페라진, 톨루엔 고리의 메틸기가 있다.
- 입체중심이 없다.

이마티닙은 2-아닐리노피리미딘 골격을 중심으로 아마이드 사슬과 3-피리딜기, N-메틸피페라진 치환 톨루엔이 결합된 방향족 분자이다. 피리미딘 고리, 페닐 고리, 피리딘 고리 세 방향족 고리가 서로 다른 연결로 이어져 있고, 메틸기와 메톡시카르보닐에서 유래한 아마이드가 곁사슬을 이룬다. 고리 질소 둘이 피리미딘 C2를 활성화한다는 사실을 구조에서 직접 읽을 수 있고, 입체중심이 없으므로 위치선택성 문제가 분리된다.

이 분자는 한 과제에서 다루는 반응 종류를 좁은 범위로 묶어 시험할 수 있어 적합하다. 에스터 아민화, 아마이드 결합 형성, 방향족 친핵 치환(SNAr) 세 반응 계열이 한 경로에 함께 나타나고, 아마이드와 아릴아민을 두 번 마주하므로 조건 화학선택성과 반응점 접근성까지 함께 묻을 수 있다. 입체중심이 없어 보호기·전입체 제어의 문제가 빠져 경로 탐색과 조건 추천의 차이를 분리해 보기 좋다.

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

SynthEx가 돌지 않아 복잡한 표적에 대한 에이전트형 경로 탐색은 보고서에서 빠졌다. 대신 AiZynthFinder 실측 경로와 모델 가중치 없이 도는 내장 템플릿 플래너의 경로를 나란히 비교했다. SynthEx의 설치 경위, Gemini 클라이언트만 있는 구조, 키가 없어 실제 실행을 못 한 사유는 6.2절에서 쓴다.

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

AiZynthFinder가 찾은 경로는 state score 0.994이며 상위 경로에 등장한 전구체 3종 모두 재고로 확인된다는 점이 출발물질 확보 가능성에 대한 근거이다. 다만 이 점수는 경로가 짧다거나 각 단계가 쉬우면서도 반드시 최적이라는 뜻은 아니고, 이 실행의 재고와 탐색 설정 안에서 이 경로가 유력하게 보였다로 읽는다.

### 3.1 경로 1 — 2단계 (AiZynthFinder 실측)

이마티닙의 아마이드 코어를 한 단계에서 세우고, 이어진 2-아닐리노피리미딘 골격을 두 번째 단계에서 도입한다. 출발 아민 둘을 먼저 아마이드로 연결해 분자 골격의 반을 만들고, 그 결과물의 아닐린 질소가 피리미딘 C2를 친핵 공격해 마지막 방향족 결합이 완성된다. 피리미딘 고리는 이미 피리딘-3-일기로 치환된 2-클로로피리미딘으로 준비한다.

![그림 2. 경로 1의 역합성 트리](../runs/imatinib/route_measured/schemes/route_tree.png){width=88%}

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

경로 1의 단계 1에서 아민기는 두 분자에 모두 있으므로, 어느 아민이 반응하는지는 이 단계의 경로 탐색이나 조건 추천만으로는 결정되지 않는다. 하나는 에스터의 벤조에이트 쪽이고 다른 하나는 다이아민의 유리 아닐린 자리이다. 이 단계 이후에 피리미딘 결합이 생기기 전까지는 MDMA와 MSD 사이의 아마이드 결합이 생긴다는 점까지가 이 단서에서 읽히는 전부이며, 이 보고서에서 어느 아민이 반응하는지 단정하지 않는다.

#### 단계 2: 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)


![그림 5. 경로 1 단계 2. 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)](../runs/imatinib/route_measured/schemes/step_02.png){width=86%}

*그림 5. 경로 1 단계 2. 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)*

- 반응물: 2-클로로-4-(피리딘-3-일)피리미딘 (`Clc1nccc(-c2cccnc2)n1`), N-(3-아미노-4-메틸페닐)-4-[(4-메틸피페라진-1-일)메틸]벤즈아마이드 (`Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`)
- 생성물: 이마티닙 (`Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`)
- 화학적 근거: 2-클로로피리미딘의 2번 자리는 고리 질소 두 개로 활성화되어 있어 팔라듐 없이도 아릴아민이 치환한다.
- 문헌: Deadman et al., Org. Biomol. Chem. 2013, 11, 1766

경로 1의 단계 2에서2-클로로-4-(피리딘-3-일)피리미딘의 피리미딘 C2가 N-(3-아미노-4-메틸페닐)-4-[(4-메틸피페라진-1-일)메틸]벤즈아마이드의 아닐린 질소에 의해 친핵 공격되어, 피리미딘 C2와 아닐린 질소 사이에 새로운 C-N 결합이 생기고 2번 자리 염소가 이탈한다. 그 결과 이마티닙의 2-아닐리노피리미딘 골격이 완성된다.

### 3.2 경로 2 — 3단계 (내장 템플릿 플래너)

이 경로는 아마이드 골격을 아마이드 결합 형성으로 별도 단계로 만들고, N-메틸피페라진 쪽 메소닐기는 N-알킬화로 도입한다. 마지막 단계에서 2-클로로피리미딘과 아닐린이 SNAr을 이루어 이마티닙의 2-아닐리노피리미딘 골격이 완성된다. 세 단계가 각각 기능기를 하나씩 조립하는 순서로 이어진다.

![그림 6. 경로 2의 역합성 트리](../runs/imatinib/route_2/schemes/route_tree.png){width=60%}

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

경로 2의 단계 1에서는 N-메틸피페라진(`CN1CCNCC1`)이 브로모아릴 쪽 친전자체를 치환해 N-알킬화 결합을 만든다. 단계 2에서는 카복실산과 아닐린이 HATU/DIPEA 조건에서 아마이드 결합을 이룬다. 단계 3에서는 2-클로로-4-(피리딘-3-일)피리미딘의 C2가 N-아릴아민에 의해 친핵 공격되어 2-아닐리노피리미딘이 만들어진다.

### 3.3 경로 3 — 4단계 (내장 템플릿 플래너)

이 경로는 N-알킬화와 아마이드 결합을 단계 2까지 진행하고, 아마이드 쪽 아민에 Boc을 걸었다가 마지막 SNAr 전에 제거한다. Boc 보호기가 있는 단계로 아마이드 아민의 반응성을 조절해 화학선택성 문제를 우회하는 전략이다. 그래서 단계가 하나 더 늘어난 대신 아민 자리의 보호가 개입한다.

![그림 7. 경로 3의 역합성 트리](../runs/imatinib/route_3/schemes/route_tree.png){width=60%}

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

경로 3의 단계 1에서는 N-메틸피페라진이 브로몀 방향족 기를 치환해 N-알킬화 결합을 만든다. 단계 2에서는 보콕시카보닐이 덮인 아닐린 쪽 카복실산이 HATU/DIPEA로 아마이드 결합을 이룬다. 단계 3에서는 TFA로 Boc이 제거되어 아닐린 질소가 노출된다. 단계 4에서는 2-클로로-4-(피리딘-3-일)피리미딘의 피리미딘 C2가 노출된 아닐린에 의해 친핵 공격되어 이마티닙의 2-아닐리노피리미딘이 완성된다.

### 3.N 경로 비교

| 경로 | 단계 수 | 탐색 근거 | 전체 수율 | 출발물질 수 |
|---|---|---|---|---|
| 1 | 2 | AiZynthFinder 실측 | 내지 않음 | 3 |
| 2 | 3 | 내장 템플릿 플래너 (평균 신뢰도 0.833) | 내지 않음 | 4 |
| 3 | 4 | 내장 템플릿 플래너 (평균 신뢰도 0.86) | 내지 않음 | 4 |

전체 수율 열이 비어 있는 경로는 단계 전부 또는 일부가 수율 모델의 적용범위 밖이라 모델 수율이 없는 경우다. 반응군 전형값을 곱해 채우지 않았다.

경로 1을 추천한다. 단계가 2개로 가장 적어 전체 수율이 덜 곱해지고, 출발물질은 3종이며 상태에서 확인되는 전구체로 이루어진다. 탐색 근거는 AiZynthFinder 실측이고, 내장된 템플릿 플래너의 경로들은 단계 수가 더 많아 부반응과 보호기 조작 부담이 커진다. 다만 수율은 이 비교의 근거에서 빠진다. 모든 단계가 적용범위 밖이라 모델 수율이 없기 때문이다.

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

두 모형의 1순위가 단계마다 겹치지 않는 것은 같은 반응의 조건을 다르게 고른 것이 아니라 서로 다른 반응을 제안한 결과이며, 이 차이는 ASKCOS가 Reaxys 계열에서, Parrot이 USPTO에서 학습한 자료 차이에서 온다. 기질 경고는 조건 선택을 직접 제약하는데, 유리 카복실산이 있으면 염기가 소비되고 팔라듐 촉매에 독이 될 수 있으며, 유리 아닐린 NH2가 있으면 아실화에서 화학선택성이 무너지고 촉매와 배위할 수 있다. 그래서 아마이드 결합이 노출된 아민을 거쳐서는 안 되며, 경로 3의 Boc 전략처럼 아민을 보호하는 쪽이 이 제약 아래에서는 더 무리가 적다. 두 모형 중 어느 쪽이 옳다고 이 결과로 가릴 수 없다.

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

경로 1의 두 단계는 모두 수율 모델의 적용범위 밖이다. 하나는 학습 그리드 어휘에 없는 에스터 아민화 반응이고, 다른 하나는 성분 구성이 Buchwald-Hartwig 학습 격자와 달라 투입된 모든 조건을 바른 할라이드·아민·촉매·리간드·염기·첨가제의 그리드로 볼 수 없기 때문이다. 그래서 이 경로의 전체 수율은 내지 않았고, 반응군 전형값을 곱해 채우지 않는다. 이 사실은 모델 수율이 없다는 뜻이며, 문헌의 84 % 보고값과 직접 비교하면 안 된다. 그 문헌은 Pd 촉매 Buchwald-Hartwig 기구를 사용한 C-N 결합 반응이고 이 보고서는 촉매 없는 SNAr로 제안했기 때문이다. 출발물질이나 이탈기의 기구가 다르면 같은 반응군이라도 보고값이 이 경로에 옮아오지 않는다. 참고로 5절 첫 표의 적용범위 안 반응에서는 같은 체크포인트가 수율을 냈고, 이 경로에서는 적용범위 판정만 나왔다.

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

경로 1의 두 단계는 모두 적용범위 밖이고 그래서 모델 수율이 없다. 반응 종류가 비슷해 보여도 학습 그리드의 성분 구성(할라이드·아민·촉매·리간드·염기·첨가제)에 맞지 않으면 모델이 그 반응을 자기 학습 공간의 반응으로 취급하지 못한다. 이 그림에서 두 단계의 유사도가 낮고 성분 구성 검사도 불일치로 끝나므로, 각 단계마다 ‘적용범위 밖이라 모델 수율이 없다’로 적는다.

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

경로 2의 세 단계도 모두 적용범위 밖이다. N-알킬화, 아마이드 결합, SNAr이라는 반응 종류 자체는 수업에서 접한 반응이지만, 각 단계의 성분 구성이 수율 모델의 학습 그리드와 맞지 않아 모델이 각 반응을 적용범위 안의 반응으로 보지 못한다. 그래서 이 경로의 단계들은 모두 적용범위 밖이고 모델 수율은 없다. 반응 종류가 같아도 성분 구성이 다르면 수율로 읽을 수 없는 이유는 같다. 할라이드·아민·촉매·리간드·염기·첨가제 구성이 학습 그리드 어휘에 없거나, 학습 반응과의 최대 Tanimoto가 0.40에 못 미치면 그 반응은 이 모델의 적용 범위의 밖으로 밀린다.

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

경로 3의 네 단계 역시 모두 적용범위 밖이고 그래서 모델 수율이 없다. Boc 보호·탈보호가 개입한 아마이드 결합과 SNAr도 성분 구성이 학습 그리드와 달라 적용범위 안으로 들어오지 못한다. 반응 종류가 같아도 성분 구성이 다르면 왜 수율로 읽을 수 없는지는 앞의 두 경로와 같다. 이 경로에서도 모든 단계가 적용범위 밖이라 모델 수율이 없다고 적는다.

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

HTE 평판 자료는 성분 격자가 고르고 한 실험실에서 나오므로 모델이 학습할 반응 공간과 측정 공간이 잘 겹친다. 그래서 같은 계열 모델이라도 높은 R²와 낮은 오차가 나온다. ELN 기록은 실험 조건이 제각각이고 측정에 개입한 변수가 많아, 같은 DRFP 표현이라도 예측이 훨씬 어렵다. 두 자료가 서로 다르므로 이 비교로 말할 수 있는 것은 모델의 우열이 아니라 자료의 난이도 차이까지이다.

### 6.2 실패 사례와 설치 우회

가중치 내려받기 호스트가 차단되어zenodo·dropbox·drive에서 모델 가중치를 바로 받지 못했고, 이 때문에 외부에서 내려받은 파일이 HTML 페이지로 와 BadGzipFile 오류가 난 적이 있다. aizynthfinder 설치 중에는 numpy 충돌로 설치가 막혔고, 이 문제는 pyarrow와 dask 버전을 맞춰 해결했다. 적용범위 게이트가 한쪽 모델에만 걸려 있던 버그가 있었고, 이 버그로 적용범위 판정이 한 모델의 결과만 반영한 것으로 보일 수 있었다. SynthEx는 미수행이다. SynthEx의 사유는 이 절에서 한 번만 적는다. 코드에 Gemini 클라이언트만 있고 Solar 어댑터와 Gemini 키가 없어 목표 분자에 실제 실행을 하지 못했다.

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

같은 반응이고 같은 체크포인트인데도 입력 문자열을 어떻게 적느냐에 따라 예측값이 움직였으며, 그 원인은 성분 순서이지 Pd 원자 표기가 아니다. 성분 순서만 바꾸었을 때 변화가 6.34~6.54 %p였고, Pd 원자 표기만 바꾸었을 때 변화는 0.33~0.53 %p였다. 토크나이저 문제가 아님을 확인한 사실도 함께 적는다. 두 입력 문자열 모두 203 토큰이었고 '[UNK]' 토큰은 없었다. 다만 이것은 반응 1건의 결과이므로 결론은 ‘표기에 민감하다’까지이다.

### 6.4 구조적 한계

템플릿 기반 탐색은 라이브러리가 아는 절단만으로 경로를 만들 수 있어, 학습한 템플릿의 범위 밖인 분자에서는 경로를 찾지 못한다. 파클리탁셀은 템플릿 라이브러리 48종에 맞는 절단이 없어 경로 탐색이 실패한 사례로, 그 결과를 "합성이 불가능하다"로 읽으면 안 된다. 재고 모형은 실제 상용 카탈로그가 아니라 탐색의 편의를 위한 재고 모형이며, 실제 구매 가능성과는 별개이다. 수율 모델의 적용범위는 Buchwald-Hartwig HTE 격자 안으로 좁고, 이 범위를 벗어나면 수율이 아니라 판정이 나온다. 어떤 모델도 위치선택성이나 입체선택성, 보호기 전략을 검사하지 않으며, 조건 추천은 기질 특이적으로 개별 기질을 겨냥하지 않고 반응 종류 수준에서 추천된다.

## 7. 결론

경로 1을 추천한다. 근거는 단계 수가 2단계로 가장 적고 출발물질 3종이 상태 확인 전구체로 이루어지며, 탐색 근거가 AiZynthFinder 실측이라는 점이다. 경로 2와 경로 3은 단계가 더 많아 부반응과 보호기 조작 부담이 커지고, 내장 템플릿 플래너 기반이라 실제 재고 확인이 따로 필요하다. 수율은 이 권고의 근거에서 빠지는데, 그 까닭은 모든 단계가 적용범위 밖이라 모델 수율이 없기 때문이다.

경로를 실제 실험에 옮기기 전에 먼저 확인할 것은 출발물질 3종의 실제 구매·조제 가능성과, 아마이드 단계와 SNAr 단계의 화학선택성이다. 단계 1의 에스터 아민화는 아민이 둘 있는 반응물 사이에서 일어나므로 어느 아민이 반응하는지 경로 탐색이나 조건 추천만으로는 정해지지 않는다. 8.4절 원자매핑이 그 판단의 근거이며, 그 전에는 이 단계를 그대로 믿지 않는다. 또 경로 2와 경로 3의 아마이드 결합은 유리 카복실산과 유리 아닐린 NH2가 공존할 때 기질 경고가 작동하므로, 아민 보호와 순서를 미리 설계해야 한다.

모델 출력 중 그대로 믿어도 되는 부분은 탐색이 찾은 경로의 골격 구조와 각 단계의 반응 종류, 그리고 적용범위 안의 단계에 대한 수율 예측이다. 적용범위 밖인 단계의 수율은 믿지 않으며, 조건 추천의 1순위가 모형마다 다른 만큼 조건도 한 모형만 믿고 고르지 않는다. 문헌 수율은 기구가 다르면 직접 비교하지 않고, 실제 실험 조건으로 바꿔 확인해야 한다.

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

단계 1의 세 화학종은 모두 반응온도 48.0 °C에서 끓는점보다 훨씬 아래에 있어 날아갈 위험은 낮다. 다만 녹는점보다 낮은 것은 첫 두 화학종뿐이고, 세 번째 화학종은 녹는점 230.32 °C보다 낮으므로 고체에서 반응시키는 상황이 된다. 단계 2의 세 화학종은 반응온도 80.0 °C에서도 모두 끓는점 아래에 있고, 녹는점은 110.8 °C와 230.32 °C, 313.38 °C로 첫 화학종만 녹는점보다 낮은 액체가 된다. 나머지 둘은 녹는점보다 낮아 고체 상태로 반응시킨다. 조회한 끓는점이 500 °C를 넘는 화학종은 큰 분자이고 추정 자체가 외삽이므로, 값이 ‘매우 높다’ 이상으로 안전을 말하지는 않는다. 표는 모든 행이 EPI Suite v4.11 MPBPWIN 직접 조회값이라는 점을 그대로 반영한다.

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

pKa 판정 열은 PM6가 산성 O–H 자리만 계산할 수 있고 N–H 자리는 계산하지 못한다는 뜻이다. 이마티닙과 많은 출발물질은 N–H 자리만 있거나 O–H와 N–H가 모두 없어, 각각 ‘계산 불가’와 ‘해당 없음’으로 적는다. 이마티닙의 생성열은 85.15559 kcal/mol이고, HOMO는 -8.451 eV, LUMO는 -0.711 eV로 간격이 7.74 eV이며 이것이 가장 좁다. 그 이유는 이마티닙이 방향족 고리 여러 개와 공액 질소를 포함해 전자 구조가 넓기 때문으로 읽는다. 생성열과 HOMO·LUMO 간격은 단일 구조 PM6 계산이고 용매 효과가 들어 있지 않으므로, 정량적 해석보다 구조의 상대적 경향을 보는 데 쓴다.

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

상대 노출도는 같은 작용기를 가진 기준 분자의 SASA로 나눈 값이고, 0.90 이상이면 노출, 0.70 미만이면 가려짐으로 읽는다. 2단계 친핵체 질소 N6의 상대 노출도는 1.123으로 노출되어 있고, 친전자체 C2는 0.971로 노출 쪽에 있다. 이 지표는 단일 입체배좌 하나만 본 결과이므로 배좌 분포를 대표한다고 말할 수 없다는 한계가 있다. 대조군 결과가 이 지표가 무엇을 잡아내는지 확인해 주는데, 아닐린·2,6-다이메틸아닐린·다이-tert-뷰틸 계열까지 가면 tert-뷰틸급 장애가 있을 때만 값이 크게 낮아진다. 그래서 ‘노출됨’은 입체적으로 전혀 문제가 없다는 뜻이 아니라 tert-뷰틸급 장애는 없다는 뜻으로 읽는다. 표 아래 3D 뷰어 화면에서 반응점 질소 N6가 분자 표면에 드러나 있고, 친전자체 C2가 피리미딘 고리 안에 드러나 있는 모습이 표의 상대 노출도와 맞물린다. 그 화면의 구조는 표의 SASA를 잰 입체배좌와 같은 파일이다.

### 8.4 원자매핑으로 본 단계별 신뢰도

| 단계 | 반응 | 신뢰도 | 결합이 바뀐 원자 |
|---|---|---|---|
| 1 | 에스터 아민화 | 0.8977 | N6 (+7), C7 (+6) |
| 2 | 방향족 친핵 치환 | 0.906 | N25 (+26), C26 (+25) |

`N6 (+7)`은 RXNMapper가 6번으로 매긴 질소가 7번 탄소와 새 결합을 얻었다는 뜻이다.

원자료: 실행 결과물의 `atom_mapping.json`

결합이 바뀐 원자는 반응이 진행되면서 새 결합이 생기거나 끊긴 원자를 말한다. 1단계는 N6가 C7과 새 결합을 얻어 에스터가 아마이드로 바뀌는 자리이고, 2단계는 N25가 C26과 새 결합을 얻어 피리미딘 C2와 아닐린 질소가 이어지는 자리이다. 두 단계가 서로 다른 아닐린 질소를 쓴다는 점이 이 표에서 드러난다. 1단계는 하나의 아닐린 질소가 에스터 탄소와 결합하고, 2단계는 다른 아닐린 질소가 피리미딘 C2와 결합한다. 신뢰도 값 0.8977과 0.906은 모델이 낸 값이며 이 보고서는 보정하지 않았다.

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

원자료: `docs/harness_runs.json`. 이 표는 이 보고서의 문장을 쓴 실행 직전까지의 기록이다. pi, feynman 등 다른 하네스는 돌리지 않았고 추측으로 채우지 않았다.

표와 숫자는 하네스가 달라도 같아야 하고, 문장의 길이와 어조는 달라도 된다는 점이 이 표의 요지이다. 자리 표시가 HTML 주석이던 시절의 회차는 작성 모델이 그것을 지우지 못해 실패했고, 눈에 보이는 한 줄 형식으로 바꾼 뒤의 회차가 한 번에 자리 표시를 전부 치환해 통과했다. 어느 회차가 한 줄 형식이었는지는 표에서 그 뒤에 처음 성공한 회차로 알 수 있다. 이 변화가 표가 보여주는 것이다.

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