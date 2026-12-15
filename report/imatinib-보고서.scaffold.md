# 이마티닙 합성 경로 예측 보고서

- **대상 물질**: 이마티닙 (C29H31N7O)
- **SMILES**: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`
- **InChIKey**: `KTUFNOKKBVMGRW-UHFFFAOYSA-N`
- **실행 일시**: 2026-12-15T15:23:27Z
- **실행 환경**: Python 3.12.3, Linux-6.18.44-fc-v1782-x86_64-with-glibc2.39
- **문장 작성**: Claude Opus 5 (초안판 — 제출본은 solar_write.py로 Solar Pro 4 재생성) — `synthesis-route-report` 스킬
- **표·그림·숫자**: 파이프라인이 생성 (작성 모델이 만들지 않았다)

## 1. 물질 선정 이유

<!-- WRITE: 이 분자가 무엇이고 어떤 적응증·표적을 갖는지 한 문단. -->
> **[작성 필요]** 이 분자가 무엇이고 어떤 적응증·표적을 갖는지 한 문단.


![그림 1. 이마티닙의 구조](../runs/imatinib/route_1/structures/target.png){width=55%}

*그림 1. 이마티닙의 구조*

<!-- WRITE: 구조적 특징 한 문단. 어떤 골격이고 어떤 작용기가 있는지. -->
> **[작성 필요]** 구조적 특징 한 문단. 어떤 골격이고 어떤 작용기가 있는지.

<!-- WRITE: 왜 이 과제의 대상으로 적합한지 한 문단. 포함된 반응 종류와 그것이 시험하는 모델 능력을 연결해서 쓸 것. -->
> **[작성 필요]** 왜 이 과제의 대상으로 적합한지 한 문단. 포함된 반응 종류와 그것이 시험하는 모델 능력을 연결해서 쓸 것.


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

<!-- WRITE: 돌지 않은 모델이 보고서에 미친 영향을 한 문단으로. docs/failures.md의 내용을 요약할 것. -->
> **[작성 필요]** 돌지 않은 모델이 보고서에 미친 영향을 한 문단으로. docs/failures.md의 내용을 요약할 것.


## 3. 합성 경로

### 3.1 경로 1 — 3단계

<!-- WRITE: 경로 1의 전략을 한 문단으로. 몇 단계이고 어떤 순서로 골격을 세우는지. -->
> **[작성 필요]** 경로 1의 전략을 한 문단으로. 몇 단계이고 어떤 순서로 골격을 세우는지.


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

<!-- WRITE: 단계 1을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지. -->
> **[작성 필요]** 단계 1을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지.


#### 단계 2: Amide coupling (acid + amine)


![그림 5. 경로 1 단계 2](../runs/imatinib/route_1/schemes/step_02.png){width=80%}

*그림 5. 경로 1 단계 2. Amide coupling (acid + amine)*

- 화학적 근거: Highest-frequency disconnection in medicinal chemistry; robust with HATU/EDC.
- 문헌: Brown & Bostrom, J. Med. Chem. 2016, 59, 4443

<!-- WRITE: 단계 2을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지. -->
> **[작성 필요]** 단계 2을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지.


#### 단계 3: SNAr on chloropyrimidine / chloroazine


![그림 6. 경로 1 단계 3](../runs/imatinib/route_1/schemes/step_03.png){width=80%}

*그림 6. 경로 1 단계 3. SNAr on chloropyrimidine / chloroazine*

- 화학적 근거: Ring nitrogen activates C2/C4; the workhorse step of 2-anilinopyrimidine kinase inhibitors.
- 문헌: Zimmermann et al., Bioorg. Med. Chem. Lett. 1997, 7, 187

<!-- WRITE: 단계 3을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지. -->
> **[작성 필요]** 단계 3을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지.


### 3.2 경로 2 — 4단계

<!-- WRITE: 경로 2의 전략을 한 문단으로. 몇 단계이고 어떤 순서로 골격을 세우는지. -->
> **[작성 필요]** 경로 2의 전략을 한 문단으로. 몇 단계이고 어떤 순서로 골격을 세우는지.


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

<!-- WRITE: 단계 1을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지. -->
> **[작성 필요]** 단계 1을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지.


#### 단계 2: Amide coupling (acid + amine)

반응식 이미지: `../runs/imatinib/route_2/schemes/step_02.png` (지면 관계로 본문에는 싣지 않았다. 경로 전체는 위 트리에 있다.)

- 화학적 근거: Highest-frequency disconnection in medicinal chemistry; robust with HATU/EDC.
- 문헌: Brown & Bostrom, J. Med. Chem. 2016, 59, 4443

<!-- WRITE: 단계 2을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지. -->
> **[작성 필요]** 단계 2을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지.


#### 단계 3: Boc deprotection (retro: install Boc)

반응식 이미지: `../runs/imatinib/route_2/schemes/step_03.png` (지면 관계로 본문에는 싣지 않았다. 경로 전체는 위 트리에 있다.)

- 화학적 근거: TFA/DCM or HCl/dioxane; essentially quantitative.
- 문헌: Greene & Wuts, Protective Groups in Organic Synthesis, 5th ed.

<!-- WRITE: 단계 3을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지. -->
> **[작성 필요]** 단계 3을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지.


#### 단계 4: SNAr on chloropyrimidine / chloroazine

반응식 이미지: `../runs/imatinib/route_2/schemes/step_04.png` (지면 관계로 본문에는 싣지 않았다. 경로 전체는 위 트리에 있다.)

- 화학적 근거: Ring nitrogen activates C2/C4; the workhorse step of 2-anilinopyrimidine kinase inhibitors.
- 문헌: Zimmermann et al., Bioorg. Med. Chem. Lett. 1997, 7, 187

<!-- WRITE: 단계 4을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지. -->
> **[작성 필요]** 단계 4을 한 문단으로 설명. 무엇이 무엇을 공격해 어떤 결합이 생기는지.


### 3.N 경로 비교

| 경로 | 단계 수 | 평균 템플릿 신뢰도 | 전체 예상 수율 | 출발물질 수 |
|---|---|---|---|---|
| 1 | 3 | 0.833 | 39.2 % | 4 |
| 2 | 4 | 0.86 | 34.1 % | 4 |

<!-- WRITE: 어느 경로를 추천하는지와 그 이유. 단계 수, 전체 수율, 출발물질 접근성, 공정 위험을 근거로 쓸 것. -->
> **[작성 필요]** 어느 경로를 추천하는지와 그 이유. 단계 수, 전체 수율, 출발물질 접근성, 공정 위험을 근거로 쓸 것.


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

<!-- WRITE: 조건 전반에 대한 해석 한 문단. 기질 경고가 조건 선택을 어떻게 제약하는지 구체적으로. -->
> **[작성 필요]** 조건 전반에 대한 해석 한 문단. 기질 경고가 조건 선택을 어떻게 제약하는지 구체적으로.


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

<!-- WRITE: 예측 수율과 문헌 수율이 어긋나는 단계를 짚고 그 이유를 쓸 것. 이탈기나 촉매가 문헌과 다른 단계는 수치를 직접 비교하면 안 된다는 점도 함께. -->
> **[작성 필요]** 예측 수율과 문헌 수율이 어긋나는 단계를 짚고 그 이유를 쓸 것. 이탈기나 촉매가 문헌과 다른 단계는 수치를 직접 비교하면 안 된다는 점도 함께.


#### 적용범위 판정

| 단계 | 성분 구성 검사 | 최대 Tanimoto | 판정 |
|---|---|---|---|
| 1 | 불일치 2개 | 0.034 | 적용범위 밖 — 예측하지 못함 |
| 2 | 불일치 2개 | 0.052 | 적용범위 밖 — 예측하지 못함 |
| 3 | 불일치 2개 | 0.06 | 적용범위 밖 — 예측하지 못함 |


![그림 9. 경로 1의 단계별 적용범위 판정](../runs/imatinib/figures/applicability_route1.png){width=80%}

*그림 9. 경로 1의 단계별 적용범위 판정. 3단계 중 0단계가 적용범위 안이다. 판정은 두 조건을 모두 만족해야 통과한다. 하나는 입력 성분 구성(할라이드·아민·촉매·리간드·염기·첨가제)이 학습 그리드 어휘에 있을 것, 다른 하나는 학습 반응과의 최대 DRFP Tanimoto 유사도가 0.40 이상일 것이다. 막대는 유사도만 보여주므로 판정 결과는 각 막대 위에 따로 적었다. 근거: Buchwald-Hartwig HTE (Dreher & Doyle) 학습 그리드 어휘와 `models/drfp_bh_domain.json`.*

<!-- WRITE: 적용범위 판정 결과를 한 문단으로 해설. 반응 종류가 같아도 성분 구성이 다르면 왜 수율로 읽을 수 없는지 설명할 것. -->
> **[작성 필요]** 적용범위 판정 결과를 한 문단으로 해설. 반응 종류가 같아도 성분 구성이 다르면 왜 수율로 읽을 수 없는지 설명할 것.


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

<!-- WRITE: 적용범위 판정 결과를 한 문단으로 해설. 반응 종류가 같아도 성분 구성이 다르면 왜 수율로 읽을 수 없는지 설명할 것. -->
> **[작성 필요]** 적용범위 판정 결과를 한 문단으로 해설. 반응 종류가 같아도 성분 구성이 다르면 왜 수율로 읽을 수 없는지 설명할 것.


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

<!-- WRITE: HTE 평판 자료와 ELN 실험 기록 자료의 성능 차이가 무엇을 뜻하는지 한 문단. 같은 지문·같은 계열 모델인데 왜 그렇게 다른지. 두 자료를 나란히 놓고 모델의 우열을 말하면 안 된다는 점을 분명히 할 것. -->
> **[작성 필요]** HTE 평판 자료와 ELN 실험 기록 자료의 성능 차이가 무엇을 뜻하는지 한 문단. 같은 지문·같은 계열 모델인데 왜 그렇게 다른지. 두 자료를 나란히 놓고 모델의 우열을 말하면 안 된다는 점을 분명히 할 것.


### 6.2 실패 사례

<!-- WRITE: docs/failures.md 의 항목을 정리. 무엇이 / 어느 단계에서 / 원문 오류 / 보고서에서 빠진 내용 / 대안 순으로. -->
> **[작성 필요]** docs/failures.md 의 항목을 정리. 무엇이 / 어느 단계에서 / 원문 오류 / 보고서에서 빠진 내용 / 대안 순으로.


### 6.3 구조적 한계

<!-- WRITE: 최소한 다음을 다룰 것: 템플릿 기반 탐색의 범위 한계, 재고 모형이 실제 카탈로그가 아니라는 점, 수율 모델의 좁은 적용범위, 위치·입체선택성과 보호기 전략을 아무 모델도 검사하지 않는다는 점, 조건 추천이 기질 특이적이지 않고 반응 종류 수준이라는 점. -->
> **[작성 필요]** 최소한 다음을 다룰 것: 템플릿 기반 탐색의 범위 한계, 재고 모형이 실제 카탈로그가 아니라는 점, 수율 모델의 좁은 적용범위, 위치·입체선택성과 보호기 전략을 아무 모델도 검사하지 않는다는 점, 조건 추천이 기질 특이적이지 않고 반응 종류 수준이라는 점.


## 7. 결론

<!-- WRITE: 추천 경로와 이유. -->
> **[작성 필요]** 추천 경로와 이유.

<!-- WRITE: 실험자가 먼저 확인해야 할 것. -->
> **[작성 필요]** 실험자가 먼저 확인해야 할 것.

<!-- WRITE: 모델 출력 중 그대로 믿어도 되는 부분과 문헌 확인이 필요한 부분. -->
> **[작성 필요]** 모델 출력 중 그대로 믿어도 되는 부분과 문헌 확인이 필요한 부분.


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

<!-- WRITE: 위 표를 해설. 각 단계 온도에서 물질이 액체인지 고체인지, 날아갈 위험이 있는지. EPI Suite 자체가 아니라 대체 추정이라는 점과 벤치마크 오차를 반드시 함께 쓸 것. 표에 없는 값을 새로 쓰지 말 것. -->
> **[작성 필요]** 위 표를 해설. 각 단계 온도에서 물질이 액체인지 고체인지, 날아갈 위험이 있는지. EPI Suite 자체가 아니라 대체 추정이라는 점과 벤치마크 오차를 반드시 함께 쓸 것. 표에 없는 값을 새로 쓰지 말 것.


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

<!-- WRITE: 위 표를 해설. pKa 판정 열의 뜻을 설명할 것: O–H 자리만 PM6로 계산하고 N–H는 '계산 불가', 둘 다 없으면 '해당 없음'이다. MOPAC이 실행되지 않았다면 입력만 만들어졌다는 사실을 분명히 쓰고 수치를 지어내지 말 것. -->
> **[작성 필요]** 위 표를 해설. pKa 판정 열의 뜻을 설명할 것: O–H 자리만 PM6로 계산하고 N–H는 '계산 불가', 둘 다 없으면 '해당 없음'이다. MOPAC이 실행되지 않았다면 입력만 만들어졌다는 사실을 분명히 쓰고 수치를 지어내지 말 것.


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

<!-- WRITE: 위 표를 해설. 상대 노출도는 같은 작용기를 가진 기준 분자의 SASA로 나눈 값이고 0.90 이상이면 노출, 0.70 미만이면 가려짐으로 읽는다. 단일 입체배좌 하나만 본 결과라는 한계를 함께 쓸 것. -->
> **[작성 필요]** 위 표를 해설. 상대 노출도는 같은 작용기를 가진 기준 분자의 SASA로 나눈 값이고 0.90 이상이면 노출, 0.70 미만이면 가려짐으로 읽는다. 단일 입체배좌 하나만 본 결과라는 한계를 함께 쓸 것.


### 8.4 하네스별 결과물 비교

<!-- WRITE: docs/harness-comparison.md 의 내용을 표로 정리하고 차이의 원인을 해설. -->
> **[작성 필요]** docs/harness-comparison.md 의 내용을 표로 정리하고 차이의 원인을 해설.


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

