# 이마티닙 합성 경로 예측 보고서

- **대상 물질**: 이마티닙 (C29H31N7O)
- **SMILES**: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`
- **InChIKey**: `KTUFNOKKBVMGRW-UHFFFAOYSA-N`
- **파이프라인 실행 일시**: 2026-12-17T01:12:27Z (표·그림·숫자를 만든 시각)
- **도구 실행 환경**: conda aizynth-env, WSL Ubuntu, CPU — aizynthfinder 4.4.1 등 예측 모델을 실제로 돌린 곳
- **보고서 생성 환경**: Python 3.13.18, Linux-6.18.44-fc-v2771-x86_64-with-glibc2.39 — 표·그림·숫자를 만든 곳
- **문장 작성**: 초안 (Claude) — Solar Pro 4 재생성 전 — `synthesis-route-report` 스킬
  - 제출본의 문장은 Solar Pro 4가 `scripts/solar_write.py`로 다시 생성해야 한다. 이 판의 문장은 아직 그 단계를 거치지 않았다.
- **표·그림·숫자**: 파이프라인이 생성 (작성 모델이 만들지 않았다)

## 1. 물질 선정 이유

이마티닙은 BCR-ABL 융합 단백질을 차단하는 표적 치료제다. 필라델피아 염색체 양성
만성 골수성 백혈병에 대해 2001년 FDA 승인을 받았다. 오리건 보건과학대학교의
Brian Druker와 제약사 신약 발굴팀을 이끌던 Nicholas Lydon이 찾아냈고, 초기 이름은
STI-571이었다 (National Cancer Institute, "How Imatinib Transformed Leukemia Treatment
and Cancer Research"). 2-아닐리노피리미딘(phenylamino-pyrimidine) 계열로 개발된
화합물이다 (Zimmermann et al., Bioorg. Med. Chem. Lett. 1996, 6, 1221).


![그림 1. 이마티닙의 구조](../runs/imatinib/route_measured/structures/target.png){width=55%}

*그림 1. 이마티닙의 구조*

2-아닐리노피리미딘 골격이 분자의 중심이다. 피리미딘의 2번 자리에 아닐린 질소가
붙고, 4번 자리에 피리딘이 붙어 있다. 아닐린 고리의 반대편에는 아마이드 결합을 통해
벤조일기가 연결되고, 그 벤젠 고리 끝에 N-메틸피페라진이 벤질 자리로 달려 있다.
작용기는 아마이드 하나, 방향족 아민 하나, 염기성 삼차 아민 둘, 방향족 질소 넷이다.
회전 가능 결합이 7개로 비교적 유연하고, cLogP 4.59에 TPSA 86.3 Å²로 경구 흡수에
적합한 영역에 있다.

이 분자는 성질이 서로 다른 결합 형성을 한 골격 안에 담고 있다. 카보닐 탄소에 아민이
붙는 아마이드 형성, 클로로피리미딘에 대한 방향족 친핵성 치환(SNAr), 그리고 벤질 자리의
N-알킬화다. 세 반응은 신뢰도와 선택성 문제가 각각 달라서, 경로 예측 모델이 어디까지
보는지를 가르기에 좋다. 아마이드를 만드는 자리에는 반응할 수 있는 아민이 둘 있고,
피리미딘에는 치환 가능한 자리가 여럿이다. 모델이 위치선택성과 화학선택성을 판정하지
못한다는 사실이 이 분자에서 바로 드러난다. 수율 모델 쪽에서도 유용하다. 두 수율 모델
모두 Buchwald-Hartwig 평판 실험으로 학습했는데, 이마티닙의 단계들은 그 격자 안에
없다. 적용범위 판정이 실제로 작동하는지 확인할 수 있는 대상이다.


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

여섯 모델 중 다섯이 돌았고 하나가 돌지 않았다. 2026-12-15 시점에는 네 종이
돌지 않았는데, 사유가 모두 코드가 아니라 가중치 배포 호스트 차단이었다.
AiZynthFinder는 Zenodo, ASKCOS는 Dropbox, Parrot은 Google Drive에서 막혀 있었다.
2026-12-16에 같은 설치를 집 노트북 WSL에서 다시 하자 세 건이 모두 풀렸고, 실제로
이마티닙을 돌린 출력이 이 보고서의 경로·조건·수율 근거다. 남은 하나는 SynthEx다.
설치와 오프라인 재생 데모는 통과했지만 코드에 Gemini 클라이언트만 있고 Upstage Solar용
어댑터가 없어 실제 분자에는 돌리지 못했다. 저장된 가짜 응답을 재생한 것은 실행이 아니므로
'미수행'으로 기록했다. 그 결과 이 보고서에 SynthEx의 경로 제안은 없다.
설치 명령, 버전 충돌을 푼 방법, 원문 오류는 `docs/failures.md`에 있다.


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

AiZynthFinder가 내놓은 상위 경로는 믿을 만한 축에 든다. state score 0.994는 이
탐색의 최대값에 가깝고, 저장된 상위 트리 8종이 전부 해결 상태다. 더 중요한 것은
전구체 쪽이다. 상위 경로의 전구체 3종이 모두 ZINC 재고 목록 안에 있어, 더 쪼갤 필요
없이 그대로 살 수 있는 물질에서 출발한다. 2단계에 102종의 경로를 찾아내고 그중 86종이
해결됐다는 것은 이 분자가 템플릿 공간 안에서 여유 있게 풀린다는 뜻이기도 하다.
다만 state score는 경로가 짧고 전구체가 재고에 있을수록 높아지는 점수이지 수율이나
실험 난이도의 지표가 아니다. 점수가 높다는 것을 "잘 될 것"으로 읽으면 안 된다.


### 3.1 경로 1 — 2단계 (AiZynthFinder 실측)

경로 1은 두 단계다. 먼저 아마이드 결합을 만들어 분자의 오른쪽 절반을 완성하고,
그다음 왼쪽의 피리미딘을 아닐린 질소에 붙여 골격을 닫는다. 출발물질은 4-메틸벤젠-1,3-
다이아민, 4-((4-메틸피페라진-1-일)메틸)벤조산 메틸 에스터, 2-클로로-4-(피리딘-3-일)
피리미딘 세 종이고 전부 재고에 있다. 산을 활성화하는 별도의 단계 없이 메틸 에스터를
그대로 아민화한다는 점이 특징이다. 피페라진 곁사슬을 따로 붙이지 않고 이미 달린 채로
사 오기 때문에 단계 수가 둘로 줄었다.


![그림 2. 경로 1의 역합성 트리](../runs/imatinib/route_measured/schemes/route_tree.png){width=78%}

*그림 2. 경로 1의 역합성 트리. 목표 분자가 위, 전구체가 아래이며 화살표 옆에 반응과 조건을 적었다. 수율은 모델이 값을 낸 단계에만 적히고, 적용범위 밖인 단계는 '예측하지 못함'으로 표시된다*

**출발물질 3종**: `COC(=O)c1ccc(CN2CCN(C)CC2)cc1`, `Cc1ccc(N)cc1N`, `Clc1nccc(-c2cccnc2)n1`


![그림 3. 경로 1의 출발물질](../runs/imatinib/route_measured/structures/starting_materials.png){width=70%}

*그림 3. 경로 1의 출발물질*

| 단계 | 반응 | 반응군 | 확장 정책 확률 | AiZynth 자체 분류 |
|---|---|---|---|---|
| 1 | 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드) | `aminolysis` | 0.6081 | 0.0 Unrecognized |
| 2 | 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘) | `snar` | 0.0006 | 0.0 Unrecognized |

반응군 열은 이 스킬이 변환을 읽고 붙인 분류다. AiZynthFinder의 자체 분류기는 두 단계 모두 `0.0 Unrecognized`를 돌려주었으므로, 반응군 이름을 AiZynthFinder가 말한 것처럼 적지 않는다.

각 단계의 반응 SMILES는 실행 결과물의 `results.json`에 있다.

#### 단계 1: 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)


![그림 4. 경로 1 단계 1. 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)](../runs/imatinib/route_measured/schemes/step_01.png){width=72%}

*그림 4. 경로 1 단계 1. 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)*

- 화학적 근거: 메틸 에스터와 아릴 아민이 아마이드로 합쳐진다. 전형적인 에스터 아민화이다.
- 문헌: Deadman et al., Org. Biomol. Chem. 2013, 11, 1766

4-메틸벤젠-1,3-다이아민의 아민 질소가 메틸 에스터의 카보닐 탄소를 공격한다.
사면체 중간체를 거쳐 메톡사이드가 빠지면서 C-N 아마이드 결합이 생긴다. 문제는 다이아민의
두 아민 중 어느 쪽이 반응하느냐다. 4번 자리 메틸기 옆의 아민은 입체적으로 불리하고
1번 자리 아민이 더 접근하기 쉽지만, 이 보고서의 어느 모델도 그 선택성을 판정하지
않는다. 남은 자유 아민이 다음 단계에서 피리미딘과 반응해야 하므로, 어느 쪽이 아실화
되는지가 경로 전체를 좌우한다. 소규모로 먼저 확인해야 할 지점이다.


#### 단계 2: 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)


![그림 5. 경로 1 단계 2. 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)](../runs/imatinib/route_measured/schemes/step_02.png){width=72%}

*그림 5. 경로 1 단계 2. 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)*

- 화학적 근거: 2-클로로피리미딘의 2번 자리는 고리 질소 두 개로 활성화되어 있어 팔라듐 없이도 아릴아민이 치환한다.
- 문헌: Deadman et al., Org. Biomol. Chem. 2013, 11, 1766

1단계에서 남은 아릴 아민의 질소가 2-클로로-4-(피리딘-3-일)피리미딘의 2번 탄소를
공격한다. 피리미딘 고리의 질소 두 개가 그 자리의 전자를 끌어당겨 놓았기 때문에
Meisenheimer 중간체가 안정화되고, 염화물이 빠지면서 2-아릴아미노피리미딘이 만들어진다.
팔라듐 촉매 없이 진행된다는 것이 이 자리의 특징이고, 2-아닐리노피리미딘 계열 억제제가
공통으로 쓰는 결합 방식이다. 다만 AiZynthFinder가 이 단계에 매긴 확장 정책 확률은
0.0006으로 매우 낮다. 정책망이 자신 있게 고른 분해가 아니라는 뜻이므로, 이 단계는
문헌 선례와 대조해 두는 편이 좋다.


### 3.2 경로 2 — 3단계 (내장 템플릿 플래너)

경로 2는 내장 템플릿 플래너가 낸 세 단계 경로다. 곁사슬을 먼저 붙이고 골격을 나중에
잇는 순서로, 4-(브로모메틸)벤조산에 N-메틸피페라진을 N-알킬화해 곁사슬을 완성하고,
그 카복실산을 다이아민과 아마이드로 묶은 뒤, 마지막에 클로로피리미딘을 SNAr로 붙인다.
AiZynthFinder가 에스터를 사 오는 쪽을 택한 데 비해 이쪽은 곁사슬을 직접 만든다.


![그림 6. 경로 2의 역합성 트리](../runs/imatinib/route_2/schemes/route_tree.png){width=78%}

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

1단계에서는 N-메틸피페라진의 자유 질소가 4-(브로모메틸)벤조산의 벤질 탄소를 공격해
브로민을 밀어낸다. 전형적인 SN2다. 벤질 자리라 반응은 빠르지만 생성물의 피페라진 질소가
아직 염기성이라 두 번째 알킬화로 사차 암모늄염이 될 수 있어, 피페라진을 과량으로 쓰거나
할라이드를 천천히 넣어 막는다. 2단계에서는 그 카복실산을 커플링 시약으로 활성화한 뒤
4-메틸벤젠-1,3-다이아민의 아민이 공격해 아마이드를 만든다. 경로 1의 1단계와 생성물은
같지만 출발 상태가 산이냐 에스터냐가 다르고, 산 쪽은 활성화제가 필요한 대신 훨씬 온화한
온도에서 끝난다. 여기서도 다이아민의 두 아민 중 어느 쪽이 반응할지는 모델이 말해 주지
않는다. 3단계에서는 남은 아릴 아민이 2-클로로-4-(피리딘-3-일)피리미딘의 2번 탄소를
공격한다. 고리 질소가 활성화한 자리라 팔라듐 없이 진행되고, 이 계열 억제제에서 가장
많이 쓰이는 결합 방식이다.


### 3.3 경로 3 — 4단계 (내장 템플릿 플래너)

경로 3은 경로 2에 보호기를 하나 더한 네 단계다. 곁사슬 N-알킬화와 아마이드 결합은
같고, 다이아민의 한쪽 아민을 Boc으로 막아 둔 상태로 아마이드를 만든 다음 Boc을 떼고
SNAr로 닫는다. 단계가 하나 늘어나는 대신 아마이드 결합에서 어느 아민이 반응할지를
화학적으로 결정해 둔다. 다만 이 Boc은 플래너가 전략적으로 설계한 것이 아니라
보호기 템플릿이 걸려서 들어온 것이다.


![그림 7. 경로 3의 역합성 트리](../runs/imatinib/route_3/schemes/route_tree.png){width=78%}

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

1·2단계는 경로 2와 같은 N-알킬화와 아마이드 결합이지만, 다이아민의 한쪽 아민이 Boc으로
막혀 있다는 점이 다르다. 반응할 수 있는 아민이 하나뿐이라 경로 2에서 문제가 되던 아실화
선택성이 여기서는 생기지 않는다. 3단계에서는 산 조건에서 Boc의 삼차 탄소-산소 결합이
끊어지고 이산화탄소와 아이소뷰틸렌이 날아가면서 아민이 드러난다. 같은 분자 안에 피페라진의
염기성 질소가 둘 있으므로 산을 충분히 쓰고 다음 단계 전에 중화해야 한다. 4단계에서는
드러난 아릴 아민이 클로로피리미딘의 2번 탄소를 공격해 골격을 닫는다. 경로 1·2의 SNAr
단계와 같은 변환이다.


### 3.N 경로 비교

| 경로 | 단계 수 | 탐색 근거 | 전체 수율 | 출발물질 수 |
|---|---|---|---|---|
| 1 | 2 | AiZynthFinder 실측 | 내지 않음 | 3 |
| 2 | 3 | 내장 템플릿 플래너 (평균 신뢰도 0.833) | 내지 않음 | 4 |
| 3 | 4 | 내장 템플릿 플래너 (평균 신뢰도 0.86) | 내지 않음 | 4 |

전체 수율 열이 비어 있는 경로는 단계 전부 또는 일부가 수율 모델의 적용범위 밖이라 모델 수율이 없는 경우다. 반응군 전형값을 곱해 채우지 않았다.

경로 1을 추천한다. **수율은 근거가 되지 못한다.** 아홉 단계 전부가 수율 모델의
적용범위 밖이라 비교할 모델 수율이 아예 없기 때문이다. 근거는 세 가지다. 첫째, 두
단계로 가장 짧다. 둘째, 출발물질 세 종이 모두 ZINC 재고 목록에 있어 더 쪼갤 필요가
없다. 셋째, 실제로 돌린 AiZynthFinder가 102종 중에서 고른 경로이고 전구체 재고까지
확인된 결과인 반면, 경로 2·3은 모델 가중치 없이 돌아가는 내장 플래너의 대조군이다.
단서는 1단계의 아마이드 선택성이다. 다이아민의 두 아민 중 어느 쪽이 아실화되는지를
이 보고서의 어느 모델도 판정하지 않았고, 그것이 어긋나면 2단계가 서지 않는다.
선택성이 확보되지 않으면 한쪽 아민을 Boc으로 막아 둔 경로 3으로 바꾸는 것이 안전하다.
단계가 넷으로 늘지만 아마이드 결합에서 생길 수 있는 혼합물을 아예 없앤다.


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

*그림 8. 경로 1의 단계별 조건 추천 비교. 왼쪽 ASKCOS context_recommender, 오른쪽 Parrot, 각각 상위 3건이고 선은 두 모형이 공유하는 성분을 잇는다. ASKCOS는 시약·촉매·염기를 내지 않는다. Parrot는 촉매를 내지 않는다. 단계 1, 단계 2에서는 두 모형의 1순위가 성분을 하나도 공유하지 않는다. 같은 반응의 조건을 다르게 고른 것이 아니라 서로 다른 반응을 제안한 것이다. 학습 자료가 다르기 때문이다(ASKCOS는 Reaxys 계열, Parrot은 USPTO). 어느 쪽이 맞는지는 이 그림이 말하지 못하므로 한쪽으로 합치지 않고 둘 다 싣는다.*

두 모형이 내는 항목부터 다르다. ASKCOS는 용매와 온도를, Parrot은 시약·촉매·용매를
내므로 표를 합치지 않고 나란히 두었다. 위 그림이 보이듯 1단계에서는 1순위가 서로 다른
반응을 가리킨다. Parrot의 트라이메틸알루미늄/톨루엔은 알루미늄 아마이드를 거쳐 에스터를
직접 아민화하는 고전적인 방법이고, ASKCOS의 메탄올 48.0 °C는 아민과 에스터를 섞는
조건에 가까워 메틸 에스터를 아릴 아민으로 치기에는 온도가 낮다. 두 모형의 학습 자료가
다르기 때문이며, 어느 쪽이 맞는지는 모형이 말해 주지 않는다. 2단계에서는 ASKCOS의
2-프로판올 80.0 °C와 Parrot의 DMF/DIPEA가 둘 다 염기성 SNAr이라는 점에서 가깝고,
ASKCOS 3순위의 염산은 피리미딘 질소를 양성자화하는 산 촉매 SNAr을 가리킨다. 시간과
분위기는 어느 모형도 내지 않아 '미확인'으로 두었고, ASKCOS의 amt는 단위 없는 상대값이라
당량으로 옮기지 않았다. 기질 쪽 제약은 둘이다. 피페라진의 염기성 질소 둘은 산 촉매
조건에서 먼저 양성자화되어 산을 소모하고, 다이아민의 자유 아민은 1단계에서 어느 쪽이
반응할지를 조건으로 통제해야 한다. 어느 모형도 그 선택성을 보지 않는다.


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

두 단계 모두 수율 모델이 값을 내지 못했다. 그래서 **전체 수율도 내지 않았다.**
단계별 값을 곱해 그럴듯한 전체 수율을 만들 수는 있지만, 곱할 값 자체가 모델이 낸 것이
아니라 반응군 전형값이므로 그렇게 만든 숫자는 어느 모델도 내놓지 않은 값이다. 그런 숫자로 경로 순위를 매기면 근거 없는 비교가 된다.

전형값을 아예 버리지도 않았다. `references/class_priors.json`에 반응군·전형값·감점
내역을 남겨 두었다. 다만 그 값들은 교재와 총설에서 흔히 인용되는 범위일 뿐 값마다
서지를 댈 수 없어 본문에는 옮기지 않았다. 수율 모델이 왜 값을 내지 못했는지는 아래
적용범위 판정에서 다룬다.

문헌 보고값과의 비교도 조심해야 한다. 이 경로의 2단계와 같은 C-N 결합을 Deadman 총설은
84 %로 보고하지만, 그 반응은 BrettPhos 팔라듐 전촉매를 쓴 Buchwald-Hartwig이고 이
경로는 촉매 없는 SNAr이다. 기구가 다르면 숫자를 나란히 놓는 것 자체가 성립하지 않는다.
1단계는 아예 대응하는 문헌값이 없다. 문헌은 같은 아마이드를 메틸 에스터가 아니라 산
염화물이나 활성화된 산에서 만들기 때문이다.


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


![그림 9. 경로 1의 단계별 적용범위 판정](../runs/imatinib/figures/applicability_route1.png){width=62%}

*그림 9. 경로 1의 단계별 적용범위 판정. 2단계 중 0단계가 적용범위 안이다. 판정은 두 조건을 모두 만족해야 통과한다. 하나는 입력 성분 구성(할라이드·아민·촉매·리간드·염기·첨가제)이 학습 그리드 어휘에 있을 것, 다른 하나는 학습 반응과의 최대 DRFP Tanimoto 유사도가 0.40 이상일 것이다. 막대는 유사도만 보여주므로 판정 결과는 각 막대 위에 따로 적었다. 근거: Buchwald-Hartwig HTE (Dreher & Doyle) 학습 그리드 어휘와 `models/drfp_bh_domain.json`.*

두 단계 모두 적용범위 밖이다. 최대 Tanimoto 유사도가 0.085와 0.06으로 문턱값 0.40에
한참 못 미치고, 성분 구성 검사에서도 각각 2개씩 학습 그리드 어휘에 없는 성분이 나왔다.
수율 모델이 학습한 것은 Buchwald-Hartwig 반응 한 가지의, 그것도 정해진 리간드 4종·
첨가제 22종·염기 3종·아릴 할라이드 15종 격자에서 아민을 4-메틸아닐린으로 고정한
조합들이다. 이마티닙의 1단계는 아예 다른 반응군이고, 2단계는 C-N 결합을 만든다는
점에서 비슷해 보이지만 팔라듐도 리간드도 염기도 첨가제도 격자에 없다. 반응군이 같다는
것만으로 수율로 읽으면 안 되는 이유가 여기 있다. 모델은 반응의 메커니즘을 배운 것이
아니라 그 격자 안에서 성분 조합이 수율을 어떻게 바꾸는지를 배웠고, 격자 밖에서는 그
학습이 근거가 되지 않는다. 그래서 두 단계 모두 '예측하지 못함'으로 적었다.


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

경로 2의 세 단계도 전부 적용범위 밖이다. N-알킬화와 아마이드 결합은 학습한 반응군
자체가 아니고, SNAr은 C-N 결합이라는 점만 겹칠 뿐 팔라듐 촉매계가 없다. 판정 기준이
반응군과 성분 구성 둘 다이기 때문에, 어느 하나만 걸려도 수율을 내지 않는다.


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

경로 3도 같다. 네 단계 모두 학습 격자 밖이고, Boc 탈보호는 애초에 수율 모델이 본 적
없는 변환이다. 결국 이번 보고서의 아홉 단계 전부가 적용범위 밖이었다. 실제 다단계
합성에서는 이것이 예외가 아니라 보통의 경우다.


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

같은 DRFP 지문을 쓰고 같은 계열의 회귀 모델인데 R²가 0.9492와 0.2315로 갈린다.
모델의 능력 차이가 아니라 자료의 차이다. Buchwald-Hartwig HTE 자료는 한 실험실에서
로봇이 같은 방식으로 돌린 평판 실험이다. 성분 격자가 고르게 채워져 있고 측정 오차가
작아, 지문이 성분 조합만 구분하면 수율이 거의 결정된다. AstraZeneca ELN 기록은 여러
화학자가 각자의 목적으로 돌린 실험을 모은 것이다. 같은 반응이라도 당량, 농도, 정제
방식, 수율을 적는 기준까지 제각각이고, 성분 공간이 성글게 채워져 있다. 그래서 같은
지문으로는 설명되지 않는 분산이 크게 남는다. 두 숫자를 나란히 놓고 "DRFP+XGBoost가
DRFP+RandomForest보다 낫다"고 말할 수 없다. 서로 다른 시험을 친 결과이기 때문이다.
실무에서 중요한 쪽은 오히려 0.23이다. 실제로 다루게 되는 자료는 평판 실험이 아니라
실험 기록에 가깝다.


### 6.2 실패 사례와 설치 우회

실패를 시간순으로 정리하면 이렇다. 2026-12-15 작업 컨테이너에서는 여섯 모델 중 넷이
돌지 않았다. AiZynthFinder는 패키지 설치까지 성공했으나 정책망과 템플릿이 Zenodo에만
있어 `zenodo.org:443 — connect_rejected, HTTP 403`으로 막혔고, ASKCOS는 Dropbox,
Parrot은 Google Drive에서 같은 방식으로 막혔다. 코드가 아니라 호스트 차단이 원인이었다.
2026-12-16 집 노트북 WSL에서 다시 설치하자 셋이 모두 풀렸다. 그 과정에서도 두 가지가
걸렸다. AiZynthFinder는 기본 설치가 numpy 1.26.4와 충돌해 pyarrow 18.1.0과
dask 2026.8.0으로 맞춰야 했고, 출력 파일이 `.json.gz` 이름인데도 실제로는 압축되지 않은
JSON이라 `gzip.open`이 `BadGzipFile`을 냈다. 둘 다 `docs/failures.md`에 명령까지 적어
두었다. 끝까지 실패한 것은 SynthEx 하나다. 설치와 오프라인 재생 데모는 통과했지만
그것은 저장된 가짜 응답을 재생한 것이고, 코드에 Gemini 클라이언트만 있어 Upstage Solar
키로는 실제 분자를 돌릴 수 없었다. 그래서 이 보고서에는 SynthEx의 경로 제안이 없고,
'사용함'으로 적지 않았다. 마지막으로 코드 쪽 버그가 하나 있었다. 적용범위 게이트가
DRFP에만 걸려 있어 Yield-BERT가 아마이드 결합에 42.6~52.0 %를 수율처럼 내고 있었다.
두 모델이 같은 격자로 학습했으므로 같은 게이트를 지나야 한다. 고치고 회귀 테스트
`test_applicability_gate_binds_every_yield_model`로 묶어 두었다.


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

같은 체크포인트에 같은 반응을 넣었는데 입력 문자열을 어떻게 적느냐에 따라 예측값이
76.65 %에서 83.52 %까지 움직인다. 이 반응은 적용범위 **안**에 있고 실제 수율이 73.14 %로
알려져 있으므로, 흔들림을 적용범위 탓으로 돌릴 수 없다. 2×2로 분해해 보면 원인이
분명하다. 성분을 늘어놓는 순서만 바꾸면 6.3~6.5 %p가 움직이고, Pd 전촉매의 원자 대괄호를
정규화하면 0.3~0.5 %p만 움직인다. 처음에는 대괄호 쪽을 원인으로 의심했는데 측정 결과는
그 가설을 기각했다. 토크나이저 문제도 아니다. 두 문자열 모두 203 토큰으로 쪼개지고
`>>`가 한 토큰으로 유지되며 `[UNK]`가 하나도 없다. 남는 설명은 모델 구조 자체다.
Yield-BERT는 서열 모델이라 입력 순서가 바뀌면 다른 서열로 본다. 화학적으로 같은 반응이
입력 표기만으로 다른 예측을 받는다는 뜻이다. 다만 이것은 반응 한 건에서 확인한 결과다.
평균적으로 몇 %p가 움직이는지, 어느 표기가 더 정확한지는 이 한 건으로 말할 수 없다.
실제 수율 73.14 %에 76.65 %가 더 가깝지만 그것도 우연일 수 있다. 그래서 입력은 학습 때
쓴 형식, 즉 원 논문 `generate_buchwald_hartwig_rxns`가 만드는 순서를 그대로 유지한다.


### 6.4 구조적 한계

이 결과를 읽을 때 믿으면 안 되는 지점이 여섯 가지 있다.

**탐색 범위.** 경로는 학습한 템플릿 안에서만 나온다. AiZynthFinder의 정책망도, 대조군인
내장 플래너의 템플릿 48종도 마찬가지다. 템플릿에 없는 결합 형성은 아예 후보에 오르지
않는다. 같은 내장 플래너로 파클리탁셀을 돌렸을 때 경로를 찾지 못한 것이 그 예다.
이것을 "합성 불가"로 읽으면 안 되고, "이 템플릿 라이브러리의 범위 밖"으로 읽어야 한다.

**재고 모형.** 경로 1의 "구입 가능"은 ZINC 목록 조회이고, 경로 2·3의 판정은 중원자 수와
복잡도로 만든 휴리스틱이다. 어느 쪽도 실제 공급사 카탈로그의 재고·가격·납기가 아니다.

**수율 모델의 좁은 적용범위.** 이번 아홉 단계 전부가 적용범위 밖이었다. 두 모델이 한
가지 반응군의 한 가지 성분 격자로만 학습되었기 때문이다. 실제 다단계 합성에서는
이것이 예외가 아니라 보통의 경우다.

**위치·입체선택성.** 어느 모델도 판정하지 않는다. 경로 1의 1단계에서 다이아민의 어느
아민이 아실화될지, 방향족 치환이 어느 자리에서 일어날지를 이 결과는 말하지 않는다.

**보호기 전략.** 플래너는 보호기를 설계하지 않는다. 템플릿이 걸리면 넣고 아니면 넣지
않는다. 경로 3에 Boc이 들어간 것은 전략적 판단이 아니라 템플릿이 걸린 결과다.
실제로는 필요한데 경로에 나타나지 않은 보호가 있을 수 있다.

**조건의 기질 특이성.** ASKCOS와 Parrot은 반응 지문을 보고 비슷한 반응들의 조건 분포를
내는 모형이다. 같은 아마이드 결합이라도 기질에 따라 최적 조건이 달라지는데 그 차이는
들어 있지 않다. 온도와 용매를 실측값처럼 읽으면 안 된다.


## 7. 결론

경로 1을 추천한다. 실제로 돌린 AiZynthFinder가 102종 중에서 고른 2단계 경로이고,
전구체 세 종이 모두 재고에 있으며, 세 경로 중 가장 짧다. 수율은 추천 근거에 넣지
않았다. 아홉 단계 전부가 수율 모델의 적용범위 밖이라 비교할 값이 없기 때문이다.
1단계의 아마이드 선택성이 전제 조건이고, 그것이 확보되지 않으면 한쪽 아민을 Boc으로
막은 경로 3으로 바꿔야 한다.

실험자가 먼저 확인할 것은 세 가지다. 첫째, 4-메틸벤젠-1,3-다이아민의 아마이드
선택성을 소규모로 확인한다. 이 결과에는 선택성 정보가 없다. 둘째, 1단계의 에스터
아민화 조건을 정한다. ASKCOS는 메탄올 48 °C를, Parrot은 톨루엔 속 트라이메틸알루미늄을
1순위로 내놓아 두 모형이 사실상 다른 반응을 가리킨다. 셋째, 2단계 SNAr의 반응 온도
80 °C에서 중간체가 안정한지 확인한다. 추정 끓는점은 그보다 훨씬 높지만 분해 온도는
어느 모델도 계산하지 않았다.

그대로 믿어도 되는 것은 경로의 연결 관계다. 각 단계의 반응식은 실제 템플릿이 적용된
결과라 원자 수지가 맞고, 생성물 구조가 목표 분자로 수렴한다. 전구체가 재고에 있다는
판정도 경로 1에 한해서는 ZINC 목록 조회다. 문헌 확인이 필요한 것은 수율과 조건이다.
수율은 아홉 단계 전부가 적용범위 밖이라 모델 값이 없고, 보고서에 남은 수율 숫자는
반응군 전형값과 문헌 보고값뿐이다. 둘 다 이 기질에 대한 예측이 아니다. 조건은 두 모형의
분포 추정이라 당량과 시간이 비어 있다. 실제 실험 전에는 같은 기질에 대한 문헌 선례를 따로 찾아야
한다.


## 8. 추가 분석

### 8.1 EPI Suite 끓는점·녹는점과 반응 온도


![그림 13. 경로 1에 등장하는 화학종 6종의 녹는점·끓는점과 각 단계의 권장 반응온도](../runs/imatinib/figures/temperature_vs_phase_route1.png){width=60%}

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

표의 여섯 행 모두 EPI Suite v4.11 MPBPWIN 직접 조회값이다. 대체 추정으로 채운 행은 없다.
여섯 화학종 모두 반응온도가 끓는점보다 한참 낮아 날아갈 위험은 없고, 여섯 종 모두
반응온도가 녹는점보다 낮다. 다만 이 비교는 순물질 기준이고 용매에 녹는 것은 계산에 넣지
않았다. 두 단계 모두 용액 반응이므로 실제 제약은 아니며, 무용매 조건에서만 문제가 된다.

조회값에도 외삽 구간이 있다. 아마이드 중간체 537.93 °C, 이마티닙 본체 715.75 °C는
500 °C를 넘는다. MPBPWIN도 추정 모듈이고 이 크기의 분자는 어느 기여도법으로도 외삽이므로
"매우 높다" 이상으로 읽으면 안 된다.

조회 전에 쓰던 대체 추정과 비교하면 기여도법의 한계가 드러난다. 다섯 종에서 끓는점은
18.9~314.5 °C, 녹는점은 46.2~531.8 °C 벌어졌고 분자가 클수록 커졌다. 12종 대조군에서
잰 평균절대오차(끓는점 13.9 °C, 녹는점 28.7 °C)는 작은 분자에서 잰 값이라 이마티닙 같은
크기에는 그대로 적용되지 않는다.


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

검증 패널이 보여주는 것은 PM6의 PKA 키워드가 적용되는 범위다. 아스피린의 카복실산
O-H와 아세트아미노펜의 페놀 O-H에서는 계산값이 바로 나왔다. 각각 3.752와 9.416이다.
벤조카인의 아민 질소는 PKA 키워드로 계산되지 않아 아닐린 기준 상대 엔탈피 순환으로
추정해 보았으나 0.133이 나와, PubChem의 수용액 값 2.51과 크게 어긋났다. 진동 엔트로피와
입체배좌 앙상블을 빼놓은 계산이라 신뢰할 수 없고, 질소 자리를 PM6로 억지로 구하면 안
된다는 실례다. 카페인의 두 값은 계산하지 않고 데이터베이스 참고값으로만 적었다.

그래서 판정 규칙은 단순하다. 가장 산성인 수소가 O-H면 계산하고, N-H 자리만 있으면
"계산 불가", 산성 O-H도 N-H도 없으면 "해당 없음"으로 적는다. 이마티닙 본체는 아마이드
N-H와 아닐린 N-H만 있고 산성 O-H가 없어 "계산 불가"다. 카복실산이 있는
4-(브로모메틸)벤조산 하나만 계산 가능으로 분류되었다.

**이번 작업 환경에는 MOPAC 실행 파일이 없어 일곱 구조에 대해 `.mop` 입력만 만들었다.**
생성열, HOMO, LUMO, 쌍극자 열이 비어 있는 것은 그 때문이다. 위 검증 패널의 값은 학교
PC에서 실제로 돌린 별개의 계산이고, 이마티닙 쪽은 아직 돌지 않았다. `MOPAC_EXE`를 주고
같은 스크립트를 돌리면 채워진다. 값을 지어내지 않았다.


### 8.3 3차원 구조와 반응물 접근성

| 단계 | 역할 | 원자 | 5 Å 내 이웃 | SASA (Å²) | 기준 SASA (Å²) | 상대 노출도 |
|---|---|---|---|---|---|---|
| 2 | 친핵체 | N | 14 | 5.12 | 4.56 | 1.123 |
| 2 | 친전자체 | C | 9 | 6.7 | 6.9 | 0.971 |

원자료: 실행 결과물의 `accessibility.csv`

경로 1에서 반응점을 자동으로 찾아낸 곳은 2단계 한 자리다. 친핵체 질소의 상대 노출도가
1.123, 친전자체 탄소가 0.971로 둘 다 "노출됨"에 해당한다. 입체 장애 때문에 이 SNAr이
느려질 이유는 없다는 뜻이다. 1단계는 에스터 아민화라 이 스크립트의 친핵체/친전자체
패턴에 걸리지 않아 표에 없다. 계산하지 못한 것이지 노출도가 낮다는 뜻이 아니다.

상대 노출도는 절대 SASA가 아니라 같은 작용기를 가진 기준 분자의 SASA로 나눈 값이다.
절대값을 쓰면 뜻이 없다. 암모니아의 질소는 가장 노출된 질소인데도 고립 구면의 0.206밖에
되지 않아, 절대값으로는 모든 반응점이 "묻혀 있다"로 나온다.

이 지표가 얼마나 예민한지는 대조군으로 확인해 두었다. 아닐린을 기준(1.000)으로
ortho 치환기를 키워 보면 2,6-다이메틸아닐린 1.015, 2,6-다이아이소프로필아닐린 1.004,
2,6-다이-tert-뷰틸아닐린 0.673이 나온다. **아이소프로필까지는 값이 거의 움직이지 않고
tert-뷰틸에서야 떨어진다.** 즉 이 지표는 아주 큰 입체 장애만 잡아낸다. 위 두 자리가
"노출됨"으로 나온 것을 "입체적으로 전혀 문제가 없다"로 읽으면 안 되고, "tert-뷰틸급
장애는 없다" 정도로 읽어야 한다.

한계는 더 있다. ETKDGv3로 좌표를 만들고 MMFF로 최적화한 입체배좌 하나의 SASA이며
앙상블을 평균하지 않았다. 회전 가능 결합이 7개인 이마티닙에서는 입체배좌에 따라
노출도가 달라질 수 있다. 용매와 반대 이온도 넣지 않았고 바닥 상태 구조를 본 것이다.
"반응이 일어난다"가 아니라 "매우 큰 입체 장애는 없다"까지만 말할 수 있다.


### 8.4 원자매핑으로 본 단계별 신뢰도

| 단계 | 반응 | 신뢰도 | 결합이 바뀐 원자 |
|---|---|---|---|
| 1 | 에스터 아민화 | 0.8977 | N6 (+7), C7 (+6) |
| 2 | 방향족 친핵 치환 | 0.906 | N25 (+26), C26 (+25) |

`N6 (+7)`은 RXNMapper가 6번으로 매긴 질소가 7번 탄소와 새 결합을 얻었다는 뜻이다.

원자료: 실행 결과물의 `atom_mapping.json`

RXNMapper는 두 단계 모두에 매핑을 붙였고 신뢰도는 0.8977과 0.906이었다. 1단계에서
아실화되는 질소와 2단계 SNAr에 쓰이는 질소가 서로 다르다. 4-메틸벤젠-1,3-다이아민의
아닐린 질소 둘 중 어느 쪽이 먼저 반응하는지는 경로 탐색도 조건 추천도 말하지 않으므로
이 매핑이 그 위치선택성에 대한 유일한 독립 근거이나, USPTO로 학습한 모델의 주의
가중치에서 나온 판단이고 실험으로 확인한 것은 아니다.


### 8.5 하네스별 결과물 비교

| 하네스 | 회차 | 실행 시각 | 결과 |
|---|---|---|---|
| opencode + solar-pro4 | 1 | 2026-12-16 | 성공 — 1분 28초, 도구 24회(Read 20, Glob 3, Write 1) |
| Claude Code + Opus 5 | 초안 | 2026-12-17 | 성공 — 쪽수·변환 확인용 초안. 제출본 아님 |
| opencode 2.6.1 + solar-pro4 | — | 2026-12-17 17:27 | 실패 — 옛 뼈대. check_numbers 2건(자료 미표기 1, 반올림 1) |
| opencode 2.6.1 + solar-pro4 | 2 | 2026-12-18 01:17 | 실패 — 자리 표시 주석 28개를 지우지 않음 |
| opencode 2.6.1 + solar-pro4 | 3 | 2026-12-18 11:33 | 성공 — 한 줄 자리 표시 형식에서 1회에 전부 치환 |

원자료: `docs/harness_runs.json`. 이 표는 이 보고서의 문장을 쓴 실행 직전까지의 기록이다. pi, feynman 등 다른 하네스는 돌리지 않았고 추측으로 채우지 않았다.

이 스킬은 숫자와 문장을 분리해 설계했다. 경로 탐색, 조건 추천, 수율 예측, 적용범위
판정, 표와 그림 생성은 결정적 코드가 맡고 보고서 문장만 언어모델이 쓴다. 그래서 하네스를
바꿨을 때 표와 숫자는 같아야 하고, 달라져도 되는 것은 문장의 길이와 어조뿐이다. 같은
명령을 두 번 돌리면 실행 시각과 출력 경로를 빼고 `results.json`이 일치했고 그림은 바이트
단위로 같았다.

2차와 3차의 차이가 이 설계의 약한 고리를 보여 준다. 자리 표시가 HTML 주석이던 2차에서는
작성 모델이 주석을 지우지 않고 문장만 덧붙였고, 주석은 docx에서 보이지 않으므로 그대로
제출됐다면 몰랐을 것이다. 보고서를 손으로 고치는 대신 자리 표시를 눈에 보이는 한 줄로
바꾸고 그 규칙을 스킬에 넣었더니 3차는 한 번에 통과했다.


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

