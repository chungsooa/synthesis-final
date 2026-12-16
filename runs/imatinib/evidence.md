# Evidence pack: 이마티닙

Generated 2026-12-16T13:22:46Z by the `synthesis-route-report` skill.
Every number below carries its source. Numbers labelled `reaction-class prior` or
`knowledge-base` are literature-typical values, not model output.

## 1. Target

- Name: 이마티닙
- SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`
- Formula: C29H31N7O  |  MW 493.62  |  exact mass 493.259
- cLogP 4.59  |  TPSA 86.3 A^2  |  HBD 2  |  HBA 7
- Rings 5 (4 aromatic)  |  rotatable bonds 7  |  stereocentres 0
- InChIKey: `KTUFNOKKBVMGRW-UHFFFAOYSA-N`

## 2. Prediction engines used in this run

| Model | Role | Status in this run | GitHub |
|---|---|---|---|
| AiZynthFinder | 합성 경로 | used | https://github.com/MolecularAI/aizynthfinder |
| ASKCOS context_recommender | 반응 조건 | used | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| Parrot | 반응 조건 | used | https://github.com/wangxr0526/Parrot |
| rxn_yields (Yield-BERT) | 산출율 | used | https://github.com/rxn4chemistry/rxn_yields |
| SynthEx | agentic route planning for complex targets | not used - package not installed (see references/models.md) | https://github.com/schwallergroup/synthex/tree/submission |
| DRFP | differential reaction fingerprint + gradient boosting yield model | used | https://github.com/reymond-group/drfp |

Route search engine: `offline-template-planner` (48 curated retro templates, stock model `surrogate-heuristic`, max depth 7, 6408 expansions).

## 3. Routes

### Route 1 - 2 steps (overall predicted yield 46.9 %)

- Mean template reliability: None
- Starting materials: `COC(=O)c1ccc(CN2CCN(C)CC2)cc1`, `Cc1ccc(N)cc1N`, `Clc1nccc(-c2cccnc2)n1`
- Tree figure (target on top, precursors below): `route_measured/schemes/route_tree.png`
- Route overview figure: `route_measured/schemes/route_overview.png`
- Starting-material figure: `route_measured/structures/starting_materials.png`

#### Step 1: 에스터 아민화 (메틸 에스터 + 방향족 1차 아민 → 아마이드)

- Reaction SMILES: `Cc1ccc(N)cc1N.COC(=O)c1ccc(CN2CCN(C)CC2)cc1>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`
- Figure: `route_measured/schemes/step_01.png`
- Reaction class: `aminolysis`; template reliability None
- Chemistry note: 메틸 에스터와 아릴 아민이 아마이드로 합쳐진다. 전형적인 에스터 아민화이다.
- Literature anchor: Deadman et al., Org. Biomol. Chem. 2013, 11, 1766

Recommended conditions (source: ASKCOS context_recommender v2 + Parrot (USPTO 모형) — 집 노트북 WSL 실측 출력):

*ASKCOS context_recommender*

| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |
|---|---|---|---|---|---|---|---|
| 1 | - | - | - | 메탄올 | 48.0 | 미확인 | 미확인 |
| 2 | - | - | - | THF | 38.1 | 미확인 | 미확인 |
| 3 | - | - | - | 메탄올 + THF | 31.4 | 미확인 | 미확인 |

- 온도는 K로 나와 °C로 바꾼 값이다. 성분 양(amt)은 단위 없는 상대값이라 옮기지 않았다. 시간·분위기는 이 모형이 내지 않는다.

*Parrot*

| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |
|---|---|---|---|---|---|---|---|
| 1 | 트라이메틸알루미늄 | - | - | 톨루엔 | 미출력 | 미출력 | 미확인 |
| 2 | - | - | - | 메탄올 | 미출력 | 미출력 | 미확인 |
| 3 | - | - | 소듐 메톡사이드 | 메탄올 | 미출력 | 미출력 | 미확인 |

- 이 모형은 온도를 내지 않는다. 염기 전용 열이 없어 염기 역할 시약도 reagent 열에 들어온다.


Predicted yield: **67 %** (source: reaction-class prior)

- rxn_yields (Yield-BERT) — 집 노트북 실측: not quoted - 적용범위 밖이라 수율로 읽지 않는다. 괄호 안 값은 모형이 내놓은 원시 출력일 뿐 수율이 아니다.
    - 반응군 불일치: 아릴 할라이드 + N-H 아민 C-N 커플링이 아님
    - 성분 구성 불일치: 학습 자료의 Ligand에 해당하는 성분 없음
    - 성분 구성 불일치: 학습 자료의 Additive에 해당하는 성분 없음
    - 성분 구성 불일치: 학습 자료의 Base에 해당하는 성분 없음
    - 성분 구성 불일치: 학습 자료의 Aryl halide에 해당하는 성분 없음
    - 성분 구성 불일치: 학습 자료의 아민(4-메틸아닐린)이 아님
    - 성분 구성 불일치: Pd 전구체 없음
- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `Cc1ccc(N)cc1N`, `COC(=O)c1ccc(CN2CCN(C)CC2)cc1`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 67 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.
    - -5 pp: second free aniline NH2: competing acylation / N-arylation

#### Step 2: 방향족 친핵 치환 (2-클로로피리미딘 + 아릴아민 → 2-아릴아미노피리미딘)

- Reaction SMILES: `Clc1nccc(-c2cccnc2)n1.Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`
- Figure: `route_measured/schemes/step_02.png`
- Reaction class: `snar`; template reliability None
- Chemistry note: 2-클로로피리미딘의 2번 자리는 고리 질소 두 개로 활성화되어 있어 팔라듐 없이도 아릴아민이 치환한다.
- Literature anchor: Deadman et al., Org. Biomol. Chem. 2013, 11, 1766

Recommended conditions (source: ASKCOS context_recommender v2 + Parrot (USPTO 모형) — 집 노트북 WSL 실측 출력):

*ASKCOS context_recommender*

| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |
|---|---|---|---|---|---|---|---|
| 1 | - | - | - | 2-프로판올 | 80.0 | 미확인 | 미확인 |
| 2 | - | - | - | 1-뷰탄올 | 98.3 | 미확인 | 미확인 |
| 3 | - | - | - | 염산 + 2-프로판올 | 80.0 | 미확인 | 미확인 |

- 온도는 K로 나와 °C로 바꾼 값이다. 성분 양(amt)은 단위 없는 상대값이라 옮기지 않았다. 시간·분위기는 이 모형이 내지 않는다.

*Parrot*

| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |
|---|---|---|---|---|---|---|---|
| 1 | - | - | DIPEA | DMF | 미출력 | 미출력 | 미확인 |
| 2 | p-톨루엔설폰산 + 물 | - | - | 1,4-다이옥세인 | 미출력 | 미출력 | 미확인 |
| 3 | - | - | 탄산 포타슘 | DMF | 미출력 | 미출력 | 미확인 |

- 이 모형은 온도를 내지 않는다. 염기 전용 열이 없어 염기 역할 시약도 reagent 열에 들어온다.


Predicted yield: **70 %** (source: reaction-class prior)

- rxn_yields (Yield-BERT) — 집 노트북 실측: not quoted - 적용범위 밖이라 수율로 읽지 않는다. 괄호 안 값은 모형이 내놓은 원시 출력일 뿐 수율이 아니다.
    - 성분 구성 불일치: 학습 자료의 Ligand에 해당하는 성분 없음
    - 성분 구성 불일치: 학습 자료의 Additive에 해당하는 성분 없음
    - 성분 구성 불일치: 학습 자료의 Base에 해당하는 성분 없음
    - 성분 구성 불일치: 학습 자료의 Aryl halide에 해당하는 성분 없음
    - 성분 구성 불일치: 학습 자료의 아민(4-메틸아닐린)이 아님
    - 성분 구성 불일치: Pd 전구체 없음
- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `Clc1nccc(-c2cccnc2)n1`, `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 70 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.
    - -5 pp: second free aniline NH2: competing acylation / N-arylation

Overall yield for route 1: **46.9 %**. 전체 값은 단계별 값을 그대로 곱한 것이다. 모든 단계를 따로 돌리고 따로 정제한다고 보았으므로, 중간체를 분리하지 않고 이어 돌리거나 회수를 넣은 공정이라면 이보다 높아진다.

### Route 2 - 3 steps (overall predicted yield 39.2 %)

- Mean template reliability: 0.833
- Starting materials: `CN1CCNCC1`, `Cc1ccc(N)cc1N`, `Clc1nccc(-c2cccnc2)n1`, `O=C(O)c1ccc(CBr)cc1`
- Tree figure (target on top, precursors below): `route_2/schemes/route_tree.png`
- Route overview figure: `route_2/schemes/route_overview.png`
- Starting-material figure: `route_2/structures/starting_materials.png`

#### Step 1: N-alkylation (amine + alkyl halide)

- Reaction SMILES: `CN1CCNCC1.O=C(O)c1ccc(CBr)cc1>>CN1CCN(Cc2ccc(C(=O)O)cc2)CC1`
- Figure: `route_2/schemes/step_01.png`
- Reaction class: `n_alkylation`; template reliability 0.7
- Chemistry note: Cheap but over-alkylation and quaternisation are common failure modes.
- Literature anchor: Salvatore et al., Tetrahedron 2001, 57, 7785

Recommended conditions (source: knowledge-base):

*내장 지식베이스*

| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |
|---|---|---|---|---|---|---|---|
| 1 | alkyl halide (1.1 eq) | - | K2CO3 (2 eq) | MeCN or DMF | 50-80 | 4-16 | air |
| 2 | alkyl halide (1.05 eq) | - | NaH (1.2 eq) | DMF or THF | 0 to 25 | 1-6 | N2 |


- Why: Mild inorganic base; KI (0.1 eq) accelerates chlorides through Finkelstein exchange.
- Why: For azole and amide N-H, where carbonate is not basic enough.
- Note: Over-alkylation to the tertiary amine or quaternary salt is the main failure mode; use the amine in excess or go through reductive amination instead.
- Substrate alert: Free carboxylic acid: it will consume amine base and can poison Pd.

Predicted yield: **70 %** (source: reaction-class prior)

- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `CN1CCNCC1`, `O=C(O)c1ccc(CBr)cc1`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 70 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.

#### Step 2: Amide coupling (acid + amine)

- Reaction SMILES: `CN1CCN(Cc2ccc(C(=O)O)cc2)CC1.Cc1ccc(N)cc1N>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`
- Figure: `route_2/schemes/step_02.png`
- Reaction class: `amide_coupling`; template reliability 0.92
- Chemistry note: Highest-frequency disconnection in medicinal chemistry; robust with HATU/EDC.
- Literature anchor: Brown & Bostrom, J. Med. Chem. 2016, 59, 4443

Recommended conditions (source: knowledge-base):

*내장 지식베이스*

| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |
|---|---|---|---|---|---|---|---|
| 1 | HATU (1.1 eq), DIPEA (3 eq) | - | DIPEA | DMF | 20-25 | 2-16 | air |
| 2 | EDC.HCl (1.2 eq), HOBt (1.2 eq) | - | Et3N (2 eq) | DCM or DMF | 0 to 25 | 4-18 | air |
| 3 | T3P (50% in EtOAc, 1.5 eq) | - | pyridine (3 eq) | EtOAc | 20-60 | 1-6 | air |


- Why: Uronium activation is fast and epimerisation-poor; the standard first choice.
- Why: Cheaper than HATU and the water-soluble urea simplifies work-up; preferred on scale.
- Why: Best option when the amine is poorly nucleophilic or the acid is hindered.
- Note: With more than one free NH2 the acylation is not chemoselective; protect the less reactive nitrogen or run the coupling before the amine is unmasked.
- Substrate alert: Free carboxylic acid: it will consume amine base and can poison Pd.
- Substrate alert: Free aniline NH2: competes in acylations and coordinates Pd.

Predicted yield: **80 %** (source: reaction-class prior)

- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `CN1CCN(Cc2ccc(C(=O)O)cc2)CC1`, `Cc1ccc(N)cc1N`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 80 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.
    - -5 pp: second free aniline NH2: competing acylation / N-arylation

#### Step 3: SNAr on chloropyrimidine / chloroazine

- Reaction SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N.Clc1nccc(-c2cccnc2)n1>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`
- Figure: `route_2/schemes/step_03.png`
- Reaction class: `snar`; template reliability 0.88
- Chemistry note: Ring nitrogen activates C2/C4; the workhorse step of 2-anilinopyrimidine kinase inhibitors.
- Literature anchor: Zimmermann et al., Bioorg. Med. Chem. Lett. 1997, 7, 187

Recommended conditions (source: knowledge-base):

*내장 지식베이스*

| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |
|---|---|---|---|---|---|---|---|
| 1 | - | - | DIPEA (2 eq) | n-BuOH or i-PrOH | 80-110 | 4-24 | air |
| 2 | - | - | K2CO3 (2 eq) | DMF or NMP | 80-120 | 2-16 | air |
| 3 | cat. HCl or TsOH (0.1 eq) | - | - | n-BuOH | 100-120 | 6-24 | air |


- Why: Protic solvents stabilise the Meisenheimer intermediate; alcohols are the usual choice.
- Why: Dipolar aprotic alternative; faster but harder to remove.
- Why: Acid catalysis helps when the azine is only weakly activated.
- Note: Fluoride beats chloride as the leaving group here, because addition and not C-X cleavage is rate-determining.
- Note: On a dichloroazine the 4-position reacts before the 2-position; running the reaction cold preserves the second chloride for a later step.
- Substrate alert: Free aniline NH2: competes in acylations and coordinates Pd.
- Substrate alert: Aryl halide: can be hydrodehalogenated under hydrogenation.

Predicted yield: **70 %** (source: reaction-class prior)

- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`, `Clc1nccc(-c2cccnc2)n1`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 70 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.
    - -5 pp: second free aniline NH2: competing acylation / N-arylation

Overall yield for route 2: **39.2 %**. 전체 값은 단계별 값을 그대로 곱한 것이다. 모든 단계를 따로 돌리고 따로 정제한다고 보았으므로, 중간체를 분리하지 않고 이어 돌리거나 회수를 넣은 공정이라면 이보다 높아진다.

### Route 3 - 4 steps (overall predicted yield 34.1 %)

- Mean template reliability: 0.86
- Starting materials: `CN1CCNCC1`, `Cc1ccc(N)cc1NC(=O)OC(C)(C)C`, `Clc1nccc(-c2cccnc2)n1`, `O=C(O)c1ccc(CBr)cc1`
- Tree figure (target on top, precursors below): `route_3/schemes/route_tree.png`
- Route overview figure: `route_3/schemes/route_overview.png`
- Starting-material figure: `route_3/structures/starting_materials.png`

#### Step 1: N-alkylation (amine + alkyl halide)

- Reaction SMILES: `CN1CCNCC1.O=C(O)c1ccc(CBr)cc1>>CN1CCN(Cc2ccc(C(=O)O)cc2)CC1`
- Figure: `route_3/schemes/step_01.png`
- Reaction class: `n_alkylation`; template reliability 0.7
- Chemistry note: Cheap but over-alkylation and quaternisation are common failure modes.
- Literature anchor: Salvatore et al., Tetrahedron 2001, 57, 7785

Recommended conditions (source: knowledge-base):

*내장 지식베이스*

| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |
|---|---|---|---|---|---|---|---|
| 1 | alkyl halide (1.1 eq) | - | K2CO3 (2 eq) | MeCN or DMF | 50-80 | 4-16 | air |
| 2 | alkyl halide (1.05 eq) | - | NaH (1.2 eq) | DMF or THF | 0 to 25 | 1-6 | N2 |


- Why: Mild inorganic base; KI (0.1 eq) accelerates chlorides through Finkelstein exchange.
- Why: For azole and amide N-H, where carbonate is not basic enough.
- Note: Over-alkylation to the tertiary amine or quaternary salt is the main failure mode; use the amine in excess or go through reductive amination instead.
- Substrate alert: Free carboxylic acid: it will consume amine base and can poison Pd.

Predicted yield: **70 %** (source: reaction-class prior)

- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `CN1CCNCC1`, `O=C(O)c1ccc(CBr)cc1`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 70 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.

#### Step 2: Amide coupling (acid + amine)

- Reaction SMILES: `CN1CCN(Cc2ccc(C(=O)O)cc2)CC1.Cc1ccc(N)cc1NC(=O)OC(C)(C)C>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1NC(=O)OC(C)(C)C`
- Figure: `route_3/schemes/step_02.png`
- Reaction class: `amide_coupling`; template reliability 0.92
- Chemistry note: Highest-frequency disconnection in medicinal chemistry; robust with HATU/EDC.
- Literature anchor: Brown & Bostrom, J. Med. Chem. 2016, 59, 4443

Recommended conditions (source: knowledge-base):

*내장 지식베이스*

| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |
|---|---|---|---|---|---|---|---|
| 1 | HATU (1.1 eq), DIPEA (3 eq) | - | DIPEA | DMF | 20-25 | 2-16 | air |
| 2 | EDC.HCl (1.2 eq), HOBt (1.2 eq) | - | Et3N (2 eq) | DCM or DMF | 0 to 25 | 4-18 | air |
| 3 | T3P (50% in EtOAc, 1.5 eq) | - | pyridine (3 eq) | EtOAc | 20-60 | 1-6 | air |


- Why: Uronium activation is fast and epimerisation-poor; the standard first choice.
- Why: Cheaper than HATU and the water-soluble urea simplifies work-up; preferred on scale.
- Why: Best option when the amine is poorly nucleophilic or the acid is hindered.
- Note: With more than one free NH2 the acylation is not chemoselective; protect the less reactive nitrogen or run the coupling before the amine is unmasked.
- Substrate alert: Free carboxylic acid: it will consume amine base and can poison Pd.
- Substrate alert: Free aniline NH2: competes in acylations and coordinates Pd.

Predicted yield: **80 %** (source: reaction-class prior)

- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `CN1CCN(Cc2ccc(C(=O)O)cc2)CC1`, `Cc1ccc(N)cc1NC(=O)OC(C)(C)C`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 80 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.
    - -5 pp: second free aniline NH2: competing acylation / N-arylation

#### Step 3: Boc deprotection (retro: install Boc)

- Reaction SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1NC(=O)OC(C)(C)C>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`
- Figure: `route_3/schemes/step_03.png`
- Reaction class: `deprotection`; template reliability 0.94
- Chemistry note: TFA/DCM or HCl/dioxane; essentially quantitative.
- Literature anchor: Greene & Wuts, Protective Groups in Organic Synthesis, 5th ed.

Recommended conditions (source: knowledge-base):

*내장 지식베이스*

| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |
|---|---|---|---|---|---|---|---|
| 1 | TFA (20-50% v/v) | - | - | DCM | 0 to 25 | 0.5-3 | air |
| 2 | HCl (4 M in dioxane, 5 eq) | - | - | dioxane or EtOAc | 0 to 25 | 1-4 | air |
| 3 | BBr3 (3 eq) | - | - | DCM | -78 to 25 | 2-12 | N2 |


- Why: Boc removal; scavenger (TIPS, 2.5%) if the cation can alkylate the substrate.
- Why: Gives the hydrochloride salt directly, often easier to isolate.
- Why: Aryl methyl ether cleavage; strongly Lewis acidic, quench cold.
- Substrate alert: Free aniline NH2: competes in acylations and coordinates Pd.

Predicted yield: **87 %** (source: reaction-class prior)

- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1NC(=O)OC(C)(C)C`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 87 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.
    - -5 pp: second free aniline NH2: competing acylation / N-arylation

#### Step 4: SNAr on chloropyrimidine / chloroazine

- Reaction SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N.Clc1nccc(-c2cccnc2)n1>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`
- Figure: `route_3/schemes/step_04.png`
- Reaction class: `snar`; template reliability 0.88
- Chemistry note: Ring nitrogen activates C2/C4; the workhorse step of 2-anilinopyrimidine kinase inhibitors.
- Literature anchor: Zimmermann et al., Bioorg. Med. Chem. Lett. 1997, 7, 187

Recommended conditions (source: knowledge-base):

*내장 지식베이스*

| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |
|---|---|---|---|---|---|---|---|
| 1 | - | - | DIPEA (2 eq) | n-BuOH or i-PrOH | 80-110 | 4-24 | air |
| 2 | - | - | K2CO3 (2 eq) | DMF or NMP | 80-120 | 2-16 | air |
| 3 | cat. HCl or TsOH (0.1 eq) | - | - | n-BuOH | 100-120 | 6-24 | air |


- Why: Protic solvents stabilise the Meisenheimer intermediate; alcohols are the usual choice.
- Why: Dipolar aprotic alternative; faster but harder to remove.
- Why: Acid catalysis helps when the azine is only weakly activated.
- Note: Fluoride beats chloride as the leaving group here, because addition and not C-X cleavage is rate-determining.
- Note: On a dichloroazine the 4-position reacts before the 2-position; running the reaction cold preserves the second chloride for a later step.
- Substrate alert: Free aniline NH2: competes in acylations and coordinates Pd.
- Substrate alert: Aryl halide: can be hydrodehalogenated under hydrogenation.

Predicted yield: **70 %** (source: reaction-class prior)

- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`, `Clc1nccc(-c2cccnc2)n1`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 70 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.
    - -5 pp: second free aniline NH2: competing acylation / N-arylation

Overall yield for route 3: **34.1 %**. 전체 값은 단계별 값을 그대로 곱한 것이다. 모든 단계를 따로 돌리고 따로 정제한다고 보았으므로, 중간체를 분리하지 않고 이어 돌리거나 회수를 넣은 공정이라면 이보다 높아진다.

## 4. What this run cannot tell you

- The route search is template-based. It can only propose disconnections that are in
  the curated library, so an unusual ring construction will simply not appear.
- Stock availability comes from the `surrogate-heuristic` model. The surrogate heuristic calls a fragment
  buyable when it is small and simple, which is optimistic: check the starting
  materials against a real supplier catalogue before quoting a price or a lead time.
- Yields labelled `reaction-class prior` are literature expectations for the class,
  not predictions from this substrate. Only values labelled `drfp-xgboost` or
  `rxn_yields` come from a trained model, and the DRFP model is quoted only inside
  its applicability domain.
- No model here checks regiochemistry, stereochemistry or protecting-group strategy.
