# 이마티닙 합성 경로 예측 보고서

- **대상 물질**: 이마티닙 (C29H31N7O)
- **SMILES**: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`
- **InChIKey**: `KTUFNOKKBVMGRW-UHFFFAOYSA-N`
- **실행 일시**: 2026-12-15T15:23:27Z
- **실행 환경**: Python 3.12.3, Linux-6.18.44-fc-v1782-x86_64-with-glibc2.39
- **문장 작성**: Claude Opus 5 (초안판 — 제출본은 solar_write.py로 Solar Pro 4 재생성) — `synthesis-route-report` 스킬
- **표·그림·숫자**: 파이프라인이 생성 (작성 모델이 만들지 않았다)

## 1. 물질 선정 이유

이마티닙은 BCR-ABL 융합 단백질을 차단하는 표적 치료제다. 필라델피아 염색체 양성
만성 골수성 백혈병에 대해 2001년 FDA 승인을 받았다. 오리건 보건과학대학교의
Brian Druker와 제약사 신약 발굴팀을 이끌던 Nicholas Lydon이 찾아냈고, 초기 이름은
STI-571이었다 (National Cancer Institute, "How Imatinib Transformed Leukemia Treatment
and Cancer Research"). 2-아닐리노피리미딘(phenylamino-pyrimidine) 계열로 개발된
화합물이다 (Zimmermann et al., Bioorg. Med. Chem. Lett. 1996, 6, 1221).


![그림 1. 이마티닙의 구조](../runs/imatinib/route_1/structures/target.png){width=55%}

*그림 1. 이마티닙의 구조*

2-아닐리노피리미딘 골격이 분자의 중심이다. 피리미딘의 2번 자리에 아닐린 질소가
붙고, 4번 자리에 피리딘이 붙어 있다. 아닐린 고리의 반대편에는 아마이드 결합을 통해
벤조일기가 연결되고, 그 벤젠 고리 끝에 N-메틸피페라진이 벤질 자리로 달려 있다.
작용기는 아마이드 하나, 방향족 아민 하나, 염기성 삼차 아민 둘, 방향족 질소 넷이다.
회전 가능 결합이 7개로 비교적 유연하고, cLogP 4.59에 TPSA 86.3 Å²로 경구 흡수에
적합한 영역에 있다.

이 분자는 서로 성질이 다른 결합 형성 세 가지를 한 골격 안에 담고 있다.
벤질 자리의 N-알킬화, 카복실산과 아릴 아민의 아마이드 결합, 클로로피리미딘에 대한
방향족 친핵성 치환(SNAr)이다. 세 반응은 신뢰도와 선택성 문제가 각각 달라서, 경로
예측 모델이 어디까지 보는지를 가르기에 좋다. 아마이드 결합 자리에는 반응할 수 있는
아민이 둘 있고, 피리미딘에는 치환 가능한 자리가 여럿이다. 모델이 위치선택성과
화학선택성을 판정하지 못한다는 사실이 이 분자에서 바로 드러난다. 수율 모델 쪽에서도
유용하다. 두 수율 모델 모두 Buchwald-Hartwig 평판 실험으로 학습했는데, 이마티닙의
세 단계는 그 격자 안에 없다. 적용범위 판정이 실제로 작동하는지 확인할 수 있는
대상이다.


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
| AiZynthFinder | retrosynthetic route prediction | 미사용 — package not installed (pip install aizynthfinder[all]) | https://github.com/MolecularAI/aizynthfinder |
| SynthEx | agentic route planning for complex targets | 미사용 — package not installed (see references/models.md) | https://github.com/schwallergroup/synthex/tree/submission |
| ASKCOSv2 context_recommender | reaction condition recommendation | 미사용 — ASKCOS_CONTEXT_URL not set; start the context_recommender container | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| Parrot | reaction condition (catalyst/solvent/reagent/temperature) prediction | 미사용 — PARROT_DIR not set; clone wangxr0526/Parrot and download its checkpoints | https://github.com/wangxr0526/Parrot |
| rxn_yields | BERT reaction-yield regression | **사용함** | https://github.com/rxn4chemistry/rxn_yields |
| DRFP | differential reaction fingerprint + gradient boosting yield model | **사용함** | https://github.com/reymond-group/drfp |

이번 실행에서 실제로 동작한 모델은 rxn_yields, DRFP이다. AiZynthFinder, SynthEx, ASKCOSv2 context_recommender, Parrot은(는) 위 표의 사유로 실행되지 않았다.

경로 탐색 엔진: `offline-template-planner` (템플릿 48종, 재고 모형 `surrogate-heuristic`, 최대 깊이 7, 확장 6408회).

여섯 모델 중 둘이 돌았고 넷이 돌지 않았다. 돌지 않은 넷의 사유는 모두 코드가 아니라
가중치 배포 경로에 있다. AiZynthFinder는 패키지 설치까지 성공했으나 정책망과 템플릿이
Zenodo에만 있어 내려받지 못했고, ASKCOS는 Dropbox, Parrot은 Google Drive에서 막혔다.
SynthEx는 설치와 오프라인 데모, 스키마 검증까지 통과했지만 코드에 Gemini 클라이언트만
있어 실제 분자에는 돌리지 못했다. 그 결과 합성 경로는 내장 템플릿 플래너가, 합성 조건은
내장 지식베이스가 대신 냈다. 보고서의 경로와 조건을 AiZynthFinder나 ASKCOS의 결과로
읽으면 안 된다. 자세한 시도 기록과 원문 오류는 `docs/failures.md`에 있다.


## 3. 합성 경로

### 3.1 경로 1 — 3단계

경로 1은 세 단계로, 곁사슬을 먼저 붙이고 골격을 나중에 잇는 순서다.
먼저 N-메틸피페라진을 4-(브로모메틸)벤조산에 알킬화해 산 조각을 완성한다.
그 산을 2-메틸-1,4-페닐렌다이아민의 한쪽 아민과 아마이드로 묶는다.
마지막으로 남은 아릴 아민이 2-클로로-4-(피리딘-3-일)피리미딘을 SNAr로 치환해
2-아닐리노피리미딘 골격을 닫는다. 평균 템플릿 신뢰도는 0.833이고, 출발물질 4종은
모두 상업적으로 흔한 화합물이다.


![그림 2. 경로 1의 역합성 트리](../runs/imatinib/route_1/schemes/route_tree.png){width=85%}

*그림 2. 경로 1의 역합성 트리. 목표 분자가 위, 전구체가 아래이며 화살표 옆에 반응·조건·예상 수율을 적었다*

**출발물질 4종**: `CN1CCNCC1`, `Cc1ccc(N)cc1N`, `Clc1nccc(-c2cccnc2)n1`, `O=C(O)c1ccc(CBr)cc1`


![그림 3. 경로 1의 출발물질](../runs/imatinib/route_1/structures/starting_materials.png){width=70%}

*그림 3. 경로 1의 출발물질*

| 단계 | 반응 | 반응군 | 템플릿 신뢰도 |
|---|---|---|---|
| 1 | N-alkylation (amine + alkyl halide) | `n_alkylation` | 0.7 |
| 2 | Amide coupling (acid + amine) | `amide_coupling` | 0.92 |
| 3 | SNAr on chloropyrimidine / chloroazine | `snar` | 0.88 |

각 단계의 반응 SMILES는 부록 C에 있다.

#### 단계 1: N-alkylation (amine + alkyl halide)


![그림 4. 경로 1 단계 1](../runs/imatinib/route_1/schemes/step_01.png){width=80%}

*그림 4. 경로 1 단계 1. N-alkylation (amine + alkyl halide)*

- 화학적 근거: Cheap but over-alkylation and quaternisation are common failure modes.
- 문헌: Salvatore et al., Tetrahedron 2001, 57, 7785

N-메틸피페라진의 자유 NH 질소가 벤질 브로마이드의 벤질 탄소를 공격해 C-N 결합을
만든다. 전형적인 이차 아민의 SN2 반응이다. 기질에 자유 카복실산이 함께 있어 아민 염기를
소모하므로 염기 당량을 넉넉히 잡아야 한다. 과알킬화로 사차 암모늄염이 생기는 것이 이
반응의 주된 실패 경로이고, 아민을 과량으로 쓰거나 환원성 아민화로 우회하는 것이 대안이다.


#### 단계 2: Amide coupling (acid + amine)


![그림 5. 경로 1 단계 2](../runs/imatinib/route_1/schemes/step_02.png){width=80%}

*그림 5. 경로 1 단계 2. Amide coupling (acid + amine)*

- 화학적 근거: Highest-frequency disconnection in medicinal chemistry; robust with HATU/EDC.
- 문헌: Brown & Bostrom, J. Med. Chem. 2016, 59, 4443

카복실산을 HATU로 활성화해 2-메틸-1,4-페닐렌다이아민의 아민 질소와 아마이드를 만든다.
다이아민의 아민 두 개 중 어느 쪽이 반응할지는 이 모델이 판정하지 않는다. 입체적으로 덜
가린 4번 자리 아민이 먼저 반응하는 것이 보통이지만, 실제로는 선택성이 떨어져 한쪽을
보호하거나 아마이드를 먼저 만든 뒤 아민을 드러내는 순서를 쓴다. 경로 2가 바로 그
보호기 전략을 택한 경로다.


#### 단계 3: SNAr on chloropyrimidine / chloroazine


![그림 6. 경로 1 단계 3](../runs/imatinib/route_1/schemes/step_03.png){width=80%}

*그림 6. 경로 1 단계 3. SNAr on chloropyrimidine / chloroazine*

- 화학적 근거: Ring nitrogen activates C2/C4; the workhorse step of 2-anilinopyrimidine kinase inhibitors.
- 문헌: Zimmermann et al., Bioorg. Med. Chem. Lett. 1997, 7, 187

아릴 아민의 질소가 2-클로로피리미딘의 2번 탄소를 공격한다. 피리미딘의 두 질소가
전자를 끌어당겨 Meisenheimer 중간체를 안정화하므로 촉매 없이 진행한다. 양성자성 용매인
n-BuOH이나 i-PrOH가 그 중간체를 안정화해 표준 용매로 쓰인다. 문헌의 이마티닙 경로는
같은 결합을 팔라듐 촉매 부흐발트-하트비히 아민화(Buchwald-Hartwig amination)로 만드는
경우가 많다. 결합은 같지만 기구가 다르므로 문헌 수율을 이 단계의 수율로 읽으면 안 된다.


### 3.2 경로 2 — 4단계

경로 2는 네 단계로, 경로 1에 Boc 보호와 탈보호를 끼워 넣은 경로다.
1단계는 경로 1과 같다. 2단계에서 다이아민 대신 한쪽 아민이 Boc으로 막힌 기질을 써서
아마이드 결합의 선택성 문제를 아예 없앤다. 3단계에서 Boc을 떼고, 4단계에서 경로 1과
같은 SNAr로 골격을 닫는다. 평균 템플릿 신뢰도가 0.860으로 경로 1보다 높은 대신
단계가 하나 늘었다.


![그림 7. 경로 2의 역합성 트리](../runs/imatinib/route_2/schemes/route_tree.png){width=85%}

*그림 7. 경로 2의 역합성 트리. 목표 분자가 위, 전구체가 아래이며 화살표 옆에 반응·조건·예상 수율을 적었다*

**출발물질 4종**: `CN1CCNCC1`, `Cc1ccc(N)cc1NC(=O)OC(C)(C)C`, `Clc1nccc(-c2cccnc2)n1`, `O=C(O)c1ccc(CBr)cc1`

| 단계 | 반응 | 반응군 | 템플릿 신뢰도 |
|---|---|---|---|
| 1 | N-alkylation (amine + alkyl halide) | `n_alkylation` | 0.7 |
| 2 | Amide coupling (acid + amine) | `amide_coupling` | 0.92 |
| 3 | Boc deprotection (retro: install Boc) | `deprotection` | 0.94 |
| 4 | SNAr on chloropyrimidine / chloroazine | `snar` | 0.88 |

각 단계의 반응 SMILES는 부록 C에 있다.

#### 단계 1: N-alkylation (amine + alkyl halide)

반응식 이미지: `../runs/imatinib/route_2/schemes/step_01.png` (지면 관계로 본문에는 싣지 않았다. 경로 전체는 위 트리에 있다.)

- 화학적 근거: Cheap but over-alkylation and quaternisation are common failure modes.
- 문헌: Salvatore et al., Tetrahedron 2001, 57, 7785

경로 1의 1단계와 같은 반응이다. N-메틸피페라진이 벤질 브로마이드를 치환한다.


#### 단계 2: Amide coupling (acid + amine)

반응식 이미지: `../runs/imatinib/route_2/schemes/step_02.png` (지면 관계로 본문에는 싣지 않았다. 경로 전체는 위 트리에 있다.)

- 화학적 근거: Highest-frequency disconnection in medicinal chemistry; robust with HATU/EDC.
- 문헌: Brown & Bostrom, J. Med. Chem. 2016, 59, 4443

경로 1의 2단계와 같은 아마이드 결합이지만, 아민 짝이 Boc으로 한쪽이 막힌 기질이다.
반응할 수 있는 아민이 하나뿐이므로 화학선택성 문제가 사라진다. 경로 1에서 지적한
선택성 위험을 설계로 없앤 자리다.


#### 단계 3: Boc deprotection (retro: install Boc)

반응식 이미지: `../runs/imatinib/route_2/schemes/step_03.png` (지면 관계로 본문에는 싣지 않았다. 경로 전체는 위 트리에 있다.)

- 화학적 근거: TFA/DCM or HCl/dioxane; essentially quantitative.
- 문헌: Greene & Wuts, Protective Groups in Organic Synthesis, 5th ed.

Boc 카바메이트를 산으로 떼어 아릴 아민을 드러낸다. TFA나 HCl/다이옥산이 표준이다.
아마이드 결합은 이 조건에서 그대로 남는다. 분자에 염기성 아민이 둘 있어 탈보호 후
염으로 잡히므로, 다음 단계 전에 중화가 필요하다.


#### 단계 4: SNAr on chloropyrimidine / chloroazine

반응식 이미지: `../runs/imatinib/route_2/schemes/step_04.png` (지면 관계로 본문에는 싣지 않았다. 경로 전체는 위 트리에 있다.)

- 화학적 근거: Ring nitrogen activates C2/C4; the workhorse step of 2-anilinopyrimidine kinase inhibitors.
- 문헌: Zimmermann et al., Bioorg. Med. Chem. Lett. 1997, 7, 187

경로 1의 3단계와 같은 SNAr다. 드러난 아릴 아민이 2-클로로피리미딘을 치환해 골격을 닫는다.


### 3.N 경로 비교

| 경로 | 단계 수 | 평균 템플릿 신뢰도 | 전체 예상 수율 | 출발물질 수 |
|---|---|---|---|---|
| 1 | 3 | 0.833 | 39.2 % | 4 |
| 2 | 4 | 0.86 | 34.1 % | 4 |

경로 1을 추천한다. 단계가 하나 적고 전체 예상 수율도 39.2 %로 경로 2의 34.1 %보다
높다. 출발물질은 두 경로 모두 네 종이고 세 종이 겹친다. 차이는 다이아민을 그대로 쓰느냐
Boc으로 한쪽을 막은 것을 쓰느냐뿐인데, 후자는 시약 값이 더 들고 공정 단계가 둘 늘어난다.
다만 이 판단에는 전제가 있다. 경로 1의 2단계에서 다이아민의 아마이드 선택성이 실제로
확보되는 경우에만 유효하다. 소규모 시험에서 선택성이 낮게 나오면 경로 2가 더 안전하다.
수율 숫자 자체는 반응 클래스 전형값에서 나왔으므로, 39.2 %와 34.1 %의 차이를 유의미한
차이로 읽으면 안 된다.


## 4. 합성 조건

### 4.1 경로 1의 조건

**단계 1 — N-alkylation (amine + alkyl halide)** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | alkyl halide (1.1 eq) | - | K2CO3 (2 eq) | MeCN or DMF | 50-80 | 4-16 | air |
| 2 | alkyl halide (1.05 eq) | - | NaH (1.2 eq) | DMF or THF | 0 to 25 | 1-6 | N2 |

- 선택 근거: Mild inorganic base; KI (0.1 eq) accelerates chlorides through Finkelstein exchange.
- 선택 근거: For azole and amide N-H, where carbonate is not basic enough.
- 주의: Over-alkylation to the tertiary amine or quaternary salt is the main failure mode; use the amine in excess or go through reductive amination instead.
- 기질 경고: Free carboxylic acid: it will consume amine base and can poison Pd.

**단계 2 — Amide coupling (acid + amine)** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | HATU (1.1 eq), DIPEA (3 eq) | - | DIPEA | DMF | 20-25 | 2-16 | air |
| 2 | EDC.HCl (1.2 eq), HOBt (1.2 eq) | - | Et3N (2 eq) | DCM or DMF | 0 to 25 | 4-18 | air |
| 3 | T3P (50% in EtOAc, 1.5 eq) | - | pyridine (3 eq) | EtOAc | 20-60 | 1-6 | air |

- 선택 근거: Uronium activation is fast and epimerisation-poor; the standard first choice.
- 선택 근거: Cheaper than HATU and the water-soluble urea simplifies work-up; preferred on scale.
- 선택 근거: Best option when the amine is poorly nucleophilic or the acid is hindered.
- 주의: With more than one free NH2 the acylation is not chemoselective; protect the less reactive nitrogen or run the coupling before the amine is unmasked.
- 기질 경고: Free carboxylic acid: it will consume amine base and can poison Pd.
- 기질 경고: Free aniline NH2: competes in acylations and coordinates Pd.

**단계 3 — SNAr on chloropyrimidine / chloroazine** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | - | - | DIPEA (2 eq) | n-BuOH or i-PrOH | 80-110 | 4-24 | air |
| 2 | - | - | K2CO3 (2 eq) | DMF or NMP | 80-120 | 2-16 | air |
| 3 | cat. HCl or TsOH (0.1 eq) | - | - | n-BuOH | 100-120 | 6-24 | air |

- 선택 근거: Protic solvents stabilise the Meisenheimer intermediate; alcohols are the usual choice.
- 선택 근거: Dipolar aprotic alternative; faster but harder to remove.
- 선택 근거: Acid catalysis helps when the azine is only weakly activated.
- 주의: Fluoride beats chloride as the leaving group here, because addition and not C-X cleavage is rate-determining.
- 주의: On a dichloroazine the 4-position reacts before the 2-position; running the reaction cold preserves the second chloride for a later step.
- 기질 경고: Free aniline NH2: competes in acylations and coordinates Pd.
- 기질 경고: Aryl halide: can be hydrodehalogenated under hydrogenation.

### 4.2 경로 2의 조건

**단계 1 — N-alkylation (amine + alkyl halide)** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | alkyl halide (1.1 eq) | - | K2CO3 (2 eq) | MeCN or DMF | 50-80 | 4-16 | air |
| 2 | alkyl halide (1.05 eq) | - | NaH (1.2 eq) | DMF or THF | 0 to 25 | 1-6 | N2 |

- 선택 근거: Mild inorganic base; KI (0.1 eq) accelerates chlorides through Finkelstein exchange.
- 선택 근거: For azole and amide N-H, where carbonate is not basic enough.
- 주의: Over-alkylation to the tertiary amine or quaternary salt is the main failure mode; use the amine in excess or go through reductive amination instead.
- 기질 경고: Free carboxylic acid: it will consume amine base and can poison Pd.

**단계 2 — Amide coupling (acid + amine)** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | HATU (1.1 eq), DIPEA (3 eq) | - | DIPEA | DMF | 20-25 | 2-16 | air |
| 2 | EDC.HCl (1.2 eq), HOBt (1.2 eq) | - | Et3N (2 eq) | DCM or DMF | 0 to 25 | 4-18 | air |
| 3 | T3P (50% in EtOAc, 1.5 eq) | - | pyridine (3 eq) | EtOAc | 20-60 | 1-6 | air |

- 선택 근거: Uronium activation is fast and epimerisation-poor; the standard first choice.
- 선택 근거: Cheaper than HATU and the water-soluble urea simplifies work-up; preferred on scale.
- 선택 근거: Best option when the amine is poorly nucleophilic or the acid is hindered.
- 주의: With more than one free NH2 the acylation is not chemoselective; protect the less reactive nitrogen or run the coupling before the amine is unmasked.
- 기질 경고: Free carboxylic acid: it will consume amine base and can poison Pd.
- 기질 경고: Free aniline NH2: competes in acylations and coordinates Pd.

**단계 3 — Boc deprotection (retro: install Boc)** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | TFA (20-50% v/v) | - | - | DCM | 0 to 25 | 0.5-3 | air |
| 2 | HCl (4 M in dioxane, 5 eq) | - | - | dioxane or EtOAc | 0 to 25 | 1-4 | air |
| 3 | BBr3 (3 eq) | - | - | DCM | -78 to 25 | 2-12 | N2 |

- 선택 근거: Boc removal; scavenger (TIPS, 2.5%) if the cation can alkylate the substrate.
- 선택 근거: Gives the hydrochloride salt directly, often easier to isolate.
- 선택 근거: Aryl methyl ether cleavage; strongly Lewis acidic, quench cold.
- 기질 경고: Free aniline NH2: competes in acylations and coordinates Pd.

**단계 4 — SNAr on chloropyrimidine / chloroazine** (출처: knowledge-base)

| 순위 | 시약 | 촉매 | 염기 | 용매 | 온도 (°C) | 시간 (h) | 분위기 |
|---|---|---|---|---|---|---|---|
| 1 | - | - | DIPEA (2 eq) | n-BuOH or i-PrOH | 80-110 | 4-24 | air |
| 2 | - | - | K2CO3 (2 eq) | DMF or NMP | 80-120 | 2-16 | air |
| 3 | cat. HCl or TsOH (0.1 eq) | - | - | n-BuOH | 100-120 | 6-24 | air |

- 선택 근거: Protic solvents stabilise the Meisenheimer intermediate; alcohols are the usual choice.
- 선택 근거: Dipolar aprotic alternative; faster but harder to remove.
- 선택 근거: Acid catalysis helps when the azine is only weakly activated.
- 주의: Fluoride beats chloride as the leaving group here, because addition and not C-X cleavage is rate-determining.
- 주의: On a dichloroazine the 4-position reacts before the 2-position; running the reaction cold preserves the second chloride for a later step.
- 기질 경고: Free aniline NH2: competes in acylations and coordinates Pd.
- 기질 경고: Aryl halide: can be hydrodehalogenated under hydrogenation.

세 단계의 조건은 모두 내장 지식베이스에서 나왔고, 반응군 수준의 전형 조건이지
이 기질에 맞춘 값이 아니다. 기질 경고가 조건 선택을 실제로 제약하는 자리가 둘 있다.
하나는 1단계와 2단계의 자유 카복실산이다. 산은 아민 염기를 중화해 소모하므로
K₂CO₃ 당량을 넉넉히 잡아야 하고, 팔라듐을 쓰는 조건이라면 촉매를 피독시킨다.
다른 하나는 2단계와 3단계의 자유 아닐린 NH₂다. 아실화에서 경쟁하고 팔라듐에 배위한다.
이 두 경고 때문에 2단계는 우로늄염 계열인 HATU/DIPEA/DMF를 1순위로 두는 것이 합리적이다.
규모가 커지면 EDC·HOBt 쪽이 요소 부산물을 물로 씻어낼 수 있어 후처리가 쉽다.
3단계의 주의 사항 중 다이클로로아진에서 4번 자리가 2번보다 먼저 반응한다는 내용은
이 기질에는 해당하지 않는다. 염소가 하나뿐이기 때문이다.


> ASKCOS·Parrot을 실행했다면 그 결과를 위 표와 **나란히** 싣고, 내장 지식베이스와 다른 부분을 명시한다. 한쪽으로 합치지 않는다. ASKCOS의 온도는 켈빈이므로 섭씨로 변환하고 원본 값을 괄호로 남긴다.

## 5. 산출율

### 5.1 경로 1

| 단계 | 반응 | 예상 수율 | 출처 |
|---|---|---|---|
| 1 | N-alkylation (amine + alkyl halide) | 70 % | 반응 클래스 문헌 전형값 |
| 2 | Amide coupling (acid + amine) | 80 % | 반응 클래스 문헌 전형값 |
| 3 | SNAr on chloropyrimidine / chloroazine | 70 % | 반응 클래스 문헌 전형값 |

단계별 값을 곱한 전체 예상 수율은 **39.2 %**다. The overall figure is the product of the per-step estimates. It assumes every step is run and purified separately, with no telescoping and no recycle, so it is a lower bound on what an optimised process would deliver.


![그림 8. 경로 1의 단계별 예측 수율(파랑)과 문헌 보고값(주황)](../runs/imatinib/figures/yield_vs_literature_route1.png){width=75%}

*그림 8. 경로 1의 단계별 예측 수율(파랑)과 문헌 보고값(주황). 문헌값 출처: Deadman, B. J.; Hopkin, M. D.; Baxendale, I. R.; Ley, S. V. The synthesis of Bcr-Abl inhibiting anticancer pharmaceutical agents imatinib, nilotinib and dasatinib. Org. Biomol. Chem. 2013, 11, 1766-1800. DOI: 10.1039/c2ob27003j 예측값은 적용범위 판정을 통과한 단계만 모델 출력이고, 나머지는 반응군 전형값이다. 문헌 반응의 이탈기·촉매가 예측과 다른 경우는 각 단계 본문에 적었다.*

세 단계 모두 예측값이 문헌값보다 낮다. 다만 세 단계 중 두 단계는 문헌 반응과 조건이
달라 직접 비교할 수 없다. 1단계의 문헌값 85 %는 메실레이트를 이탈기로 쓴 반응이고,
이번 예측은 벤질 브로마이드를 가정했다. 3단계의 문헌값 84 %는 팔라듐 촉매
부흐발트-하트비히 아민화의 값이고, 이번 예측은 촉매 없는 SNAr이다. 결합은 같아도
기구가 다르므로 수치를 나란히 두고 모델이 과소평가했다고 말할 수 없다.
직접 비교가 가능한 것은 2단계뿐이다. 예측 80 %에 문헌 87 % 이상으로, 이번 예측 조건인
HATU/DIPEA/DMF가 문헌의 우로늄염 조건과 같은 계열이기 때문이다. 7 %p 차이는 반응 클래스
전형값이 특정 기질의 최적화된 수율보다 낮게 잡히는 경향에서 온다.


#### 적용범위 판정

| 단계 | 성분 구성 검사 | 최대 Tanimoto | 판정 |
|---|---|---|---|
| 1 | 불일치 2개 | 0.034 | 적용범위 밖 — 예측하지 못함 |
| 2 | 불일치 2개 | 0.052 | 적용범위 밖 — 예측하지 못함 |
| 3 | 불일치 2개 | 0.06 | 적용범위 밖 — 예측하지 못함 |


![그림 9. 경로 1의 단계별 적용범위 판정](../runs/imatinib/figures/applicability_route1.png){width=80%}

*그림 9. 경로 1의 단계별 적용범위 판정. 3단계 중 0단계가 적용범위 안이다. 판정은 두 조건을 모두 만족해야 통과한다. 하나는 입력 성분 구성(할라이드·아민·촉매·리간드·염기·첨가제)이 학습 그리드 어휘에 있을 것, 다른 하나는 학습 반응과의 최대 DRFP Tanimoto 유사도가 0.40 이상일 것이다. 막대는 유사도만 보여주므로 판정 결과는 각 막대 위에 따로 적었다. 근거: Buchwald-Hartwig HTE (Dreher & Doyle) 학습 그리드 어휘와 `models/drfp_bh_domain.json`.*

세 단계 모두 적용범위 밖으로 판정되었고, 두 수율 모델 중 어느 쪽도 숫자를 내지 않았다.
학습 반응과의 최대 DRFP Tanimoto 유사도가 0.034에서 0.060 사이로 기준값 0.40에 크게
못 미치고, 성분 구성 검사도 전부 불일치다. 반응 종류가 같아도 수율로 읽을 수 없는 이유는
두 모델이 학습한 것이 "반응 종류"가 아니라 "특정 성분 격자 위에서의 수율 분포"이기
때문이다. Buchwald-Hartwig 평판 실험은 아릴 할라이드 15종, 아민 1종, 촉매 1종, 리간드 4종,
염기 3종, 첨가제 22종을 조합해 만든 자료다. 모델은 그 조합 안에서 어떤 짝이 잘 돌고 어떤
짝이 죽는지를 외웠다. 격자 밖의 아마이드 결합에 그 지식을 적용하면 외삽이고, 외삽한
숫자는 모델이 틀렸는지조차 알 수 없다. 그래서 이 자리에는 반응 클래스 문헌 전형값을
쓰고, 그것이 이 기질에 대한 예측이 아니라는 점을 표에 함께 적었다.


### 5.2 경로 2

| 단계 | 반응 | 예상 수율 | 출처 |
|---|---|---|---|
| 1 | N-alkylation (amine + alkyl halide) | 70 % | 반응 클래스 문헌 전형값 |
| 2 | Amide coupling (acid + amine) | 80 % | 반응 클래스 문헌 전형값 |
| 3 | Boc deprotection (retro: install Boc) | 87 % | 반응 클래스 문헌 전형값 |
| 4 | SNAr on chloropyrimidine / chloroazine | 70 % | 반응 클래스 문헌 전형값 |

단계별 값을 곱한 전체 예상 수율은 **34.1 %**다. The overall figure is the product of the per-step estimates. It assumes every step is run and purified separately, with no telescoping and no recycle, so it is a lower bound on what an optimised process would deliver.

#### 적용범위 판정

| 단계 | 성분 구성 검사 | 최대 Tanimoto | 판정 |
|---|---|---|---|
| 1 | 불일치 2개 | 0.034 | 적용범위 밖 — 예측하지 못함 |
| 2 | 불일치 2개 | 0.059 | 적용범위 밖 — 예측하지 못함 |
| 3 | 불일치 1개 | 0.059 | 적용범위 밖 — 예측하지 못함 |
| 4 | 불일치 2개 | 0.06 | 적용범위 밖 — 예측하지 못함 |

경로 2의 네 단계도 모두 적용범위 밖이다. 판정 근거는 경로 1과 같다. Boc 탈보호 단계는
애초에 수율 모델이 다룰 수 있는 반응군이 아니다.


## 6. AI 모델의 성능과 한계

### 6.1 모델별 정량 성능

| 모델 | 자료 | split | R² | RMSE | MAE |
|---|---|---|---|---|---|
| DRFP + XGBoost | Buchwald-Hartwig HTE (Dreher & Doyle) | FullCV_01 held-out 1187건 | 0.9492 | 6.216 % | 4.15 % |
| Yield-BERT (rxn_yields) | Buchwald-Hartwig HTE (Dreher & Doyle) | FullCV_01 held-out 1187건 (동일 split) | 0.9483 | 6.27 % | 4.207 % |
| DRFP + RandomForest | AstraZeneca ELN 실험 기록 | held-out | 0.2315 | — | 20.80 % (기준선 26.36 %) |

위 표의 마지막 줄은 **다른 자료**에서 나온 값이다. 앞의 줄들과 나란히 놓고 모델의 우열을 말할 수 없다. HTE 평판 자료는 성분 격자가 고르고 측정이 한 실험실에서 나와 쉽고, ELN 기록은 조건이 제각각이라 어렵다.


![그림 10. 수율 모델의 held-out R²](../runs/imatinib/figures/model_benchmarks.png){width=72%}

*그림 10. 수율 모델의 held-out R². 막대마다 자료와 split을 함께 적었다. 위 두 막대는 Buchwald-Hartwig HTE 평판 자료(Dreher & Doyle) FullCV_01 held-out 1,187건이고, 아래 막대는 AstraZeneca ELN 실험 기록 held-out이다. 서로 다른 자료이므로 같은 축 위에 있다고 해서 모델의 우열을 뜻하지 않는다. 같은 split에서 DRFP+XGBoost와 Yield-BERT가 각각 0.9492, 0.9483으로 일치한다는 점이, 높은 값이 누출이 아니라 자료 자체의 균질함에서 온다는 근거다.*


![그림 11. Buchwald-Hartwig HTE (Dreher & Doyle) FullCV_01 held-out 1,187건에 대한...](../runs/imatinib/figures/parity_heldout.png){width=85%}

*그림 11. Buchwald-Hartwig HTE (Dreher & Doyle) FullCV_01 held-out 1,187건에 대한 측정 수율 대 예측 수율. 점선은 완전 일치선이다. DRFP + XGBoost R² 0.9492, Yield-BERT (rxn_yields) R² 0.9483. 두 모델은 서로 독립이지만 같은 split에서 거의 같은 값을 낸다. 이 그림은 모델이 적용범위 안에서는 잘 맞는다는 근거이며, 이마티닙 각 단계가 적용범위 밖이라는 판정과 함께 읽어야 한다. 출처: 이 과제에서 직접 학습·평가한 결과(`models/drfp_bh_metrics.json`, `models/rxn_yields_validation.json`).*

같은 계열의 지문과 모델인데 R² 0.9492와 0.2315로 갈린다. 차이는 모델이 아니라 자료에서
온다. Buchwald-Hartwig HTE 자료는 성분 격자를 정해 놓고 한 실험실에서 같은 장비로 3,955건을
측정한 평판 실험이다. 조건 변수가 통제되어 있고, 수율의 변동이 성분 조합으로 거의 다
설명된다. AstraZeneca ELN 기록은 여러 연구자가 여러 해에 걸쳐 각자 조건으로 돌린 실험
노트다. 같은 반응이라도 규모, 정제 방법, 기록 습관이 다르고, 수율에는 화학이 아닌 요인이
섞인다. 그래서 자료 자체에 설명되지 않는 변동이 크고, 어떤 모델을 써도 R²가 올라가지
않는다. 두 숫자를 나란히 놓고 모델의 우열을 말할 수 없다. 오히려 읽어야 할 것은,
Buchwald-Hartwig HTE 평판 자료의 FullCV_01 held-out에서
R² 0.9492가 나왔다고 해서 그 성능이 실제 실험실 기록에 그대로 옮겨가지 않는다는 점이다. 이번 이마티닙 단계들이 전부 적용범위 밖으로 판정된 것도 같은 맥락이다.


### 6.2 실패 사례

실패는 여섯 건이고, 성격이 셋으로 나뉜다.

첫째, 가중치 배포 호스트 차단이 네 건이다. AiZynthFinder는 `download_public_data`를
실행했을 때 `zenodo.org:443 — connect_rejected, HTTP 403`으로 멈췄다. 패키지 설치는
성공했으므로 코드 문제가 아니다. ASKCOS는 `www.dropbox.com`, Parrot은 `drive.google.com`에서
같은 형태로 막혔다. 대체 경로로 `huggingface.co`도 시도했으나 역시 차단되었다.
보고서에서 빠진 것은 AiZynthFinder의 역합성 경로와 ASKCOS·Parrot의 조건 예측이고,
대신 내장 템플릿 플래너와 내장 지식베이스를 썼다.

둘째, 모델 추상화 부재가 한 건이다. SynthEx는 `uv sync --frozen`으로 설치되었고
오프라인 데모가 통과했으며 `reaction validate`, `route validate`, `validate-run`이
모두 스키마 검증을 통과했다. 그러나 실제 분자를 돌리려면 LLM 호출이 필요한데 코드에
Gemini 클라이언트만 있다. Solar Pro 4로 바꿔 끼울 지점이 없어 어댑터를 새로 써야 한다.
"사용했으나 실제 분자에는 실패"가 정확한 표현이고, 대안은 없다.

셋째, 이쪽에서 만든 결함이 두 건이고 둘 다 고쳤다. Yield-BERT를 Buchwald-Hartwig HTE
(Dreher & Doyle) FullCV_01 held-out 1,187건으로 재평가했을 때 첫 값이 R² 0.8613으로 나와
체크포인트 기록값 0.9485와 어긋났다. 원인은 체크포인트의 어휘사전이 `>>`를 한 토큰으로
갖는데 직접 쓴 정규식이 그것을 쪼개 반응물·생성물 경계에 `[UNK]` 두 개를 넣은 것이었다.
정규식을 고치고 같은 자료, 같은 split으로 재평가해 R² 0.9483을 얻었다. 다른 하나는
적용범위 판정이 DRFP에만 걸려 있어 Yield-BERT가 학습한 적 없는 아마이드 결합에
42.6–52.0 %를 그대로 내던 문제다.
두 모델이 같은 게이트를 거치도록 고치고 회귀 테스트를 추가했다.


### 6.3 구조적 한계

이 결과를 읽을 때 믿으면 안 되는 지점이 여섯 가지 있다.

**탐색 범위.** 경로는 템플릿 48종 안에서만 나온다. 템플릿에 없는 결합 형성은 아예
후보에 오르지 않는다. 같은 플래너로 파클리탁셀을 돌렸을 때 경로를 찾지 못한 것이
그 예다. 이것을 "합성 불가"로 읽으면 안 되고, "이 템플릿 라이브러리의 범위 밖"으로
읽어야 한다.

**재고 모형.** 출발물질이 "구입 가능하다"는 판정은 실제 카탈로그 조회가 아니라
중원자 수, 고리 수, 분자량, 복잡도로 만든 휴리스틱이다. 실제로는 팔지 않는 화합물이
출발물질로 나올 수 있고, 반대로 파는 중간체가 더 쪼개질 수 있다.

**수율 모델의 좁은 적용범위.** 이번 일곱 단계 전부가 적용범위 밖이었다. 두 모델이
한 가지 반응군의 한 가지 성분 격자로만 학습되었기 때문이다. 실제 다단계 합성에서는
이것이 예외가 아니라 보통의 경우다.

**위치·입체선택성.** 어느 모델도 판정하지 않는다. 경로 1의 2단계에서 다이아민의 어느
아민이 아실화될지, 방향족 치환이 어느 자리에서 일어날지를 이 결과는 말하지 않는다.

**보호기 전략.** 플래너는 보호기를 설계하지 않는다. 템플릿이 걸리면 넣고 아니면 넣지
않는다. 경로 2에 Boc이 들어간 것은 전략적 판단이 아니라 템플릿이 걸린 결과다.
실제로는 필요한데 경로에 나타나지 않은 보호가 있을 수 있다.

**조건의 기질 특이성.** 조건 표는 반응군 수준의 전형값이다. 같은 아마이드 결합이라도
기질에 따라 최적 조건이 달라지는데 그 차이는 들어 있지 않다. 온도와 당량을 실측값처럼
읽으면 안 된다.


## 7. 결론

경로 1을 추천한다. 세 단계로 짧고 출발물질 네 종이 모두 흔하며, 평균 템플릿 신뢰도
0.833으로 세 반응 모두 문헌에서 잘 확립된 변환이다. 다만 2단계의 아마이드 선택성이
전제 조건이고, 그것이 확보되지 않으면 Boc으로 한쪽을 막은 경로 2로 바꿔야 한다.

실험자가 먼저 확인할 것은 세 가지다. 첫째, 2-메틸-1,4-페닐렌다이아민의 아마이드
선택성을 소규모로 확인한다. 이 결과에는 선택성 정보가 없다. 둘째, 1단계의 자유
카복실산이 염기를 소모하는 양을 감안해 K₂CO₃ 당량을 잡는다. 셋째, 3단계 SNAr의 반응
온도 80–110 °C에서 중간체가 안정한지 확인한다. 추정 끓는점은 그보다 훨씬 높지만
분해 온도는 어느 모델도 계산하지 않았다.

그대로 믿어도 되는 것은 경로의 연결 관계다. 각 단계의 반응식은 실제 반응 템플릿을
적용해 생성한 것이라 원자 수지가 맞고, 생성물 구조가 목표 분자로 수렴한다.
문헌 확인이 필요한 것은 수율과 조건이다. 수율은 전부 반응 클래스 전형값이고,
조건은 반응군 수준의 표준값이다. 문헌 수율과의 비교에서도 1단계와 3단계는 이탈기와
촉매가 달라 직접 비교가 성립하지 않았다. 실제 실험 전에는 같은 기질에 대한 문헌
선례를 따로 찾아야 한다.


## 8. 추가 분석

### 8.1 EPI Suite 끓는점·녹는점과 반응 온도


![그림 12. 경로 1에 등장하는 화학종 9종의 추정 녹는점·끓는점과 각 단계의 권장 반응온도](../runs/imatinib/figures/temperature_vs_phase_route1.png){width=85%}

*그림 12. 경로 1에 등장하는 화학종 9종의 추정 녹는점·끓는점과 각 단계의 권장 반응온도. 권장 반응온도가 추정 녹는점보다 낮은 화학종: O=C(O)c1ccc(CBr)cc1 (단계 1), CN1CCN(Cc2ccc(C(=O)O)cc2)CC1 (단계 1), Cc1ccc(N)cc1N (단계 2) 외 5종. 다만 이 비교는 순물질 기준이고 용매에 녹는 것은 계산에 넣지 않았으므로, 용액 반응에서는 문제가 되지 않는 경우가 대부분이다. 무용매 조건일 때만 실제 제약이 된다. 추정 녹는점이 추정 끓는점보다 높게 나온 화학종: CN1CCN(Cc2ccc(C(=O)O)cc2)CC1 (단계 1), CN1CCN(Cc2ccc(C(=O)O)cc2)CC1 (단계 2). 물리적으로 불가능한 값이므로 이 행의 추정은 쓰지 않는다. 추정 끓는점이 500°C를 넘어 Joback 기여도법의 신뢰 범위를 벗어난 화학종: Cc1ccc(NC(=O)c2ccc(CN3CCN(C)C… (단계 2), Cc1ccc(NC(=O)c2ccc(CN3CCN(C)C… (단계 3), Cc1ccc(NC(=O)c2ccc(CN3CCN(C)C… (단계 3). 기여도법은 작은 분자로 맞춘 방법이라 큰 분자에서는 외삽이다. 녹는점과 끓는점은 EPI Suite MPBPWIN을 대신한 Joback 기여도법(끓는점)과 Stein-Brown 보정(녹는점) 추정값이며 측정값이 아니다. 12종 대조군에서 끓는점 평균절대오차 13.9°C, 녹는점 28.7°C였다. 분해 온도는 어느 방법으로도 추정하지 않았으므로, 끓는점 아래라는 것이 그 온도에서 안전하다는 뜻은 아니다.*

| 단계 | 화학종 | MW | 추정 녹는점 (°C) | 추정 끓는점 (°C) | 반응온도 (°C) | 기여도 적용률 |
|---|---|---|---|---|---|---|
| 1 | CN1CCNCC1 | 100.16 | 43.5 | 108.0 | 50-80 | 1.0 |
| 1 | O=C(O)c1ccc(CBr)cc1 | 215.05 | 166.1 | 305.2 | 50-80 | 0.82 |
| 1 | CN1CCN(Cc2ccc(C(=O)O)cc2)CC1 | 234.3 | 365.7 | 343.7 | 50-80 | 0.88 |
| 2 | CN1CCN(Cc2ccc(C(=O)O)cc2)CC1 | 234.3 | 365.7 | 343.7 | 20-25 | 0.88 |
| 2 | Cc1ccc(N)cc1N | 122.17 | 113.5 | 249.5 | 20-25 | 1.0 |
| 2 | Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N | 338.46 | 527.0 | 685.6 | 20-25 | 0.96 |
| 3 | Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N | 338.46 | 527.0 | 685.6 | 80-110 | 0.96 |
| 3 | Clc1nccc(-c2cccnc2)n1 | 191.62 | 195.4 | 261.9 | 80-110 | 1.0 |
| 3 | Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1 | 493.62 | 845.2 | 1030.2 | 80-110 | 0.97 |

원자료: `../runs/imatinib/episuite/estimates.csv`

경로 1의 아홉 화학종 모두 권장 반응온도가 추정 끓는점보다 낮다. 반응계에서 날아갈
위험이 있는 화학종은 없다는 뜻이다. 가장 여유가 적은 것은 1단계의 N-메틸피페라진으로,
추정 끓는점 108 °C에 반응온도 50–80 °C라 환류에 가깝다. 밀폐하지 않고 80 °C까지
올리면 손실이 생길 수 있다.

반응온도가 추정 녹는점보다 낮은 화학종은 여럿이지만, 이 비교는 순물질 기준이고 용매에
녹는 것은 계산에 넣지 않았다. 세 단계 모두 용액 반응이므로 실제 제약은 아니다.
무용매 조건에서만 문제가 된다.

추정이 실패한 자리가 둘 있다. 1단계와 2단계에 걸쳐 나오는 4-((4-메틸피페라진-1-일)메틸)
벤조산은 추정 녹는점 365.7 °C가 추정 끓는점 343.7 °C보다 높게 나왔다. 물리적으로
불가능한 값이므로 이 행의 추정은 쓰지 않는다. 아마이드 중간체와 이마티닙 본체는 추정
끓는점이 685.6 °C와 1030.2 °C로 나왔는데, Joback 기여도법은 작은 분자로 맞춘 방법이라
이 범위는 외삽이다.

이 값들은 EPI Suite MPBPWIN의 출력이 아니라 대체 추정이다. Joback 기여도법으로 끓는점을
구하고 Stein-Brown 보정으로 녹는점을 구했다. 12종 대조군에서 끓는점 평균절대오차 13.9 °C,
녹는점 28.7 °C였다. 녹는점 쪽 오차가 두 배 이상 크고, N-메틸피페라진 한 종에서만 49.5 °C가
어긋났다. 녹는점 추정은 끓는점 추정보다 훨씬 덜 믿어야 한다.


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
| route1_sm1 | 입력만 생성 (MOPAC 미설치) | — | — | — | — | 계산 불가 — N–H 자리만 있음. PM6로 N–H pKa를 내지 않는다 |
| route1_sm2 | 입력만 생성 (MOPAC 미설치) | — | — | — | — | 계산 불가 — N–H 자리만 있음. PM6로 N–H pKa를 내지 않는다 |
| route1_sm3 | 입력만 생성 (MOPAC 미설치) | — | — | — | — | 해당 없음 — 산성 O–H도 N–H도 없음 |
| route1_sm4 | 입력만 생성 (MOPAC 미설치) | — | — | — | — | O–H 1자리에 대해 PM6 pKa 계산 가능 |
| route2_sm2 | 입력만 생성 (MOPAC 미설치) | — | — | — | — | 계산 불가 — N–H 자리만 있음. PM6로 N–H pKa를 내지 않는다 |

원자료: `../runs/imatinib/mopac/summary.csv`

검증 패널이 보여주는 것은 PM6의 PKA 키워드가 적용되는 범위다. 아스피린의 카복실산
O-H와 아세트아미노펜의 페놀 O-H에서는 계산값이 바로 나왔다. 각각 3.752와 9.416이다.
벤조카인의 아민 질소는 PKA 키워드로 계산되지 않아 아닐린을 기준으로 한 상대 엔탈피
순환으로 추정해 보았으나 0.133이 나왔다. PubChem의 수용액 값 2.51과 크게 어긋난다.
진동 엔트로피와 입체배좌 앙상블을 빼놓은 계산이라 신뢰할 수 없고, 질소 자리를 PM6로
억지로 구하면 안 된다는 실례다. 카페인의 두 값은 아예 계산하지 않고 데이터베이스
참고값으로만 적었다.

그래서 판정 규칙은 단순하다. 가장 산성인 수소가 O-H면 계산하고, N-H 자리만 있으면
"계산 불가"로, 산성 O-H도 N-H도 없으면 "해당 없음"으로 적는다.

이 규칙을 이마티닙 경로에 적용하면 이마티닙 본체는 "계산 불가"다. 아마이드 N-H와
아닐린 N-H만 있고 산성 O-H가 없다. 출발물질 중에서는 4-(브로모메틸)벤조산 하나만
카복실산 O-H가 있어 계산 가능으로 분류되었다.

이번 작업 환경에는 MOPAC 실행 파일이 없어 여섯 구조에 대해 `.mop` 입력만 만들었다.
생성열, HOMO, LUMO, 쌍극자 열이 모두 비어 있는 것은 그 때문이다. 학교 PC에서
`MOPAC_EXE`를 주고 같은 스크립트를 돌리면 채워진다. 값을 지어내지 않았다.


### 8.3 3차원 구조와 반응물 접근성

| 단계 | 역할 | 원자 | 5 Å 내 이웃 | SASA (Å²) | 기준 SASA (Å²) | 상대 노출도 |
|---|---|---|---|---|---|---|
| 1 | 친핵체 | N | 6 | 5.52 | 4.91 | 1.124 |
| 1 | 친전자체 | C | 7 | 2.1 | 1.44 | 1.458 |
| 2 | 친핵체 | N | 7 | 4.62 | 4.94 | 0.935 |
| 2 | 친전자체 | C | 8 | 5.46 | 4.72 | 1.157 |
| 3 | 친핵체 | N | 14 | 5.12 | 4.56 | 1.123 |
| 3 | 친전자체 | C | 9 | 6.7 | 6.9 | 0.971 |

원자료: `../runs/imatinib/geometry/accessibility.csv`

경로 1의 반응점 여섯 자리 모두 상대 노출도가 0.935에서 1.458 사이로, 전부 "노출됨"으로
판정되었다. 입체 장애 때문에 반응이 느려질 자리는 없다는 뜻이다.

상대 노출도는 절대 SASA 값이 아니라 같은 작용기를 가진 기준 분자의 SASA로 나눈 값이다.
절대 SASA 비율을 그대로 쓰면 뜻이 없기 때문이다. 암모니아의 질소는 가장 노출된 질소인데도
고립 구면의 0.206밖에 되지 않는다. 자기 자신에게 붙은 수소가 나머지를 가리기 때문이고,
절대값으로 보면 모든 반응점이 "묻혀 있다"로 나온다.

다만 이 지표가 얼마나 예민한지는 대조군으로 확인해 두어야 한다. 아닐린을 기준(1.000)으로
ortho 치환기를 키워 보면 2,6-다이메틸아닐린 1.015, 2,6-다이아이소프로필아닐린 1.004,
2,6-다이-tert-뷰틸아닐린 0.673이 나온다. **아이소프로필까지는 값이 거의 움직이지 않고
tert-뷰틸에서야 떨어진다.** 즉 이 지표는 아주 큰 입체 장애만 잡아낸다. 경로 1의 여섯
자리가 모두 "노출됨"으로 나온 것을 "입체적으로 전혀 문제가 없다"로 읽으면 안 되고,
"tert-뷰틸급 장애는 없다" 정도로 읽어야 한다.

한계는 더 있다. 입체배좌 하나만 계산한 결과다. ETKDGv3로 좌표를 만들고 MMFF로 최적화한
구조 한 개의 SASA이며, 입체배좌 앙상블을 평균하지 않았다. 회전 가능 결합이 7개인
이마티닙에서는 입체배좌에 따라 노출도가 달라질 수 있다. 용매 분자와 반대 이온도 넣지
않았고, 전이 상태가 아니라 바닥 상태 구조를 본 것이다. "반응이 일어난다"가 아니라
"매우 큰 입체 장애는 없다"까지만 말할 수 있다.


### 8.4 하네스별 결과물 비교

이 스킬은 숫자와 문장을 분리해 설계했다. 경로 탐색, 조건 추천, 수율 예측, 적용범위
판정, 그림 생성은 결정적 코드가 맡고, 보고서 문장만 언어모델이 쓴다. 그래서 하네스를
바꿨을 때 달라져야 하는 것과 달라지면 안 되는 것이 처음부터 나뉘어 있다.

결정성을 먼저 확인했다. 같은 명령을 두 번 돌려 비교한 결과, 실행 시각과 출력 경로를
빼면 `results.json` 33,521자가 완전히 일치했고, 트리 경로도와 목적물 구조 그림은 바이트
단위로 같았다. 소요 시간만 85.0초와 87.9초로 달랐다. 난수를 쓰는 자리가 없고 3D 좌표
생성도 고정 시드를 쓰기 때문이다.

| 하네스 | 실행 여부 | 결과 |
|---|---|---|
| Claude Code (Opus 5) | 실행함 | 경로 2종, 모델 2종 실행, 문장 자리 28개 생성 |
| opencode + solar-pro4 (이전 과제의 다른 스킬) | 실행함 | 웹 검색 기반 경로 정리, 숫자 출처 없음, 재현 불가 |
| opencode + solar-pro4 (이 스킬) | 미실행 | API 키가 이 작업 환경에 없다 |
| pi, feynman | 미실행 | 돌리지 않았다 |

이전 과제의 opencode + solar-pro4 조합과의 대비가 이번 설계의 근거다. 그때의 스킬은
Python이 없는 Windows 환경을 전제로 모델의 웹 검색에 경로와 숫자를 맡겼다. 같은 질문을
두 번 하면 다른 답이 나오고, 숫자에 출처를 붙일 수 없었다. 지금은 숫자를 코드가 만들고
모델은 그것을 해석하는 문장만 쓴다.

비교할 때 볼 것은 네 가지다. `results.json`과 보고서의 표·숫자는 하네스가 달라도 같아야
하고, 달라지면 스킬의 결함이다. 문장의 길이와 어조는 달라도 된다. 가장 중요한 항목은
적용범위 밖 단계를 숫자로 바꿔 쓰지 않는지다. 문체 규칙이 그것을 금지하는데도 모델에
따라 지시를 어기고 숫자를 지어내는 경우가 있다. 그런 일이 생기면 어느 단계에서였는지를
`docs/harness-comparison.md`에 기록한다. 아직 돌리지 않은 하네스는 추측으로 채우지 않았다.


## 부록 A. 실행 명령

```bash
python3 -W ignore skills/synthesis-route-report/scripts/run_pipeline.py \
  --smiles "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1" \
  --name "이마티닙" --out /home/claude/synthesis-final/runs/imatinib
```

전체 실행 시간: 85.0 초

## 부록 C. 단계별 반응 SMILES

경로 1:

1. `CN1CCNCC1.O=C(O)c1ccc(CBr)cc1>>CN1CCN(Cc2ccc(C(=O)O)cc2)CC1`
2. `CN1CCN(Cc2ccc(C(=O)O)cc2)CC1.Cc1ccc(N)cc1N>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`
3. `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N.Clc1nccc(-c2cccnc2)n1>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`

경로 2:

1. `CN1CCNCC1.O=C(O)c1ccc(CBr)cc1>>CN1CCN(Cc2ccc(C(=O)O)cc2)CC1`
2. `CN1CCN(Cc2ccc(C(=O)O)cc2)CC1.Cc1ccc(N)cc1NC(=O)OC(C)(C)C>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1NC(=O)OC(C)(C)C`
3. `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1NC(=O)OC(C)(C)C>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`
4. `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N.Clc1nccc(-c2cccnc2)n1>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`

## 부록 B. 참고 문헌

- Salvatore et al., Tetrahedron 2001, 57, 7785
- Brown & Bostrom, J. Med. Chem. 2016, 59, 4443
- Zimmermann et al., Bioorg. Med. Chem. Lett. 1997, 7, 187
- Greene & Wuts, Protective Groups in Organic Synthesis, 5th ed.
- AiZynthFinder: https://github.com/MolecularAI/aizynthfinder
- SynthEx: https://github.com/schwallergroup/synthex/tree/submission
- ASKCOSv2 context_recommender: https://gitlab.com/mlpds_mit/askcosv2/context_recommender
- Parrot: https://github.com/wangxr0526/Parrot
- rxn_yields: https://github.com/rxn4chemistry/rxn_yields
- DRFP: https://github.com/reymond-group/drfp

