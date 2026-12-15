# Evidence pack: 이마티닙

Generated 2026-12-15T15:23:27Z by the `synthesis-route-report` skill.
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
| AiZynthFinder | retrosynthetic route prediction | not used - package not installed (pip install aizynthfinder[all]) | https://github.com/MolecularAI/aizynthfinder |
| SynthEx | agentic route planning for complex targets | not used - package not installed (see references/models.md) | https://github.com/schwallergroup/synthex/tree/submission |
| ASKCOSv2 context_recommender | reaction condition recommendation | not used - ASKCOS_CONTEXT_URL not set; start the context_recommender container | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| Parrot | reaction condition (catalyst/solvent/reagent/temperature) prediction | not used - PARROT_DIR not set; clone wangxr0526/Parrot and download its checkpoints | https://github.com/wangxr0526/Parrot |
| rxn_yields | BERT reaction-yield regression | used | https://github.com/rxn4chemistry/rxn_yields |
| DRFP | differential reaction fingerprint + gradient boosting yield model | used | https://github.com/reymond-group/drfp |

Route search engine: `offline-template-planner` (48 curated retro templates, stock model `surrogate-heuristic`, max depth 7, 6408 expansions).

## 3. Routes

### Route 1 - 3 steps (overall predicted yield 39.2 %)

- Mean template reliability: 0.833
- Starting materials: `CN1CCNCC1`, `Cc1ccc(N)cc1N`, `Clc1nccc(-c2cccnc2)n1`, `O=C(O)c1ccc(CBr)cc1`
- Tree figure (target on top, precursors below): `route_1/schemes/route_tree.png`
- Route overview figure: `route_1/schemes/route_overview.png`
- Starting-material figure: `route_1/structures/starting_materials.png`

#### Step 1: N-alkylation (amine + alkyl halide)

- Reaction SMILES: `CN1CCNCC1.O=C(O)c1ccc(CBr)cc1>>CN1CCN(Cc2ccc(C(=O)O)cc2)CC1`
- Figure: `route_1/schemes/step_01.png`
- Reaction class: `n_alkylation`; template reliability 0.7
- Chemistry note: Cheap but over-alkylation and quaternisation are common failure modes.
- Literature anchor: Salvatore et al., Tetrahedron 2001, 57, 7785

Recommended conditions (source: knowledge-base):

| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |
|---|---|---|---|---|---|---|---|
| 1 | alkyl halide (1.1 eq) | - | K2CO3 (2 eq) | MeCN or DMF | 50-80 | 4-16 | air |
| 2 | alkyl halide (1.05 eq) | - | NaH (1.2 eq) | DMF or THF | 0 to 25 | 1-6 | N2 |

- Why: Mild inorganic base; KI (0.1 eq) accelerates chlorides through Finkelstein exchange.
- Why: For azole and amide N-H, where carbonate is not basic enough.
- Note: Over-alkylation to the tertiary amine or quaternary salt is the main failure mode; use the amine in excess or go through reductive amination instead.
- Substrate alert: Free carboxylic acid: it will consume amine base and can poison Pd.

Predicted yield: **70 %** (source: reaction-class prior)

- rxn_yields (BERT regression, Buchwald-Hartwig fine-tune): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `CN1CCNCC1`, `O=C(O)c1ccc(CBr)cc1`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `CN1CCNCC1`, `O=C(O)c1ccc(CBr)cc1`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 70 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.

#### Step 2: Amide coupling (acid + amine)

- Reaction SMILES: `CN1CCN(Cc2ccc(C(=O)O)cc2)CC1.Cc1ccc(N)cc1N>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`
- Figure: `route_1/schemes/step_02.png`
- Reaction class: `amide_coupling`; template reliability 0.92
- Chemistry note: Highest-frequency disconnection in medicinal chemistry; robust with HATU/EDC.
- Literature anchor: Brown & Bostrom, J. Med. Chem. 2016, 59, 4443

Recommended conditions (source: knowledge-base):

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

- rxn_yields (BERT regression, Buchwald-Hartwig fine-tune): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `CN1CCN(Cc2ccc(C(=O)O)cc2)CC1`, `Cc1ccc(N)cc1N`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `CN1CCN(Cc2ccc(C(=O)O)cc2)CC1`, `Cc1ccc(N)cc1N`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 80 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.
    - -5 pp: second free aniline NH2: competing acylation / N-arylation

#### Step 3: SNAr on chloropyrimidine / chloroazine

- Reaction SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N.Clc1nccc(-c2cccnc2)n1>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`
- Figure: `route_1/schemes/step_03.png`
- Reaction class: `snar`; template reliability 0.88
- Chemistry note: Ring nitrogen activates C2/C4; the workhorse step of 2-anilinopyrimidine kinase inhibitors.
- Literature anchor: Zimmermann et al., Bioorg. Med. Chem. Lett. 1997, 7, 187

Recommended conditions (source: knowledge-base):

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

- rxn_yields (BERT regression, Buchwald-Hartwig fine-tune): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`, `Clc1nccc(-c2cccnc2)n1`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`, `Clc1nccc(-c2cccnc2)n1`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 70 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.
    - -5 pp: second free aniline NH2: competing acylation / N-arylation

Overall yield for route 1: **39.2 %**. The overall figure is the product of the per-step estimates. It assumes every step is run and purified separately, with no telescoping and no recycle, so it is a lower bound on what an optimised process would deliver.

### Route 2 - 4 steps (overall predicted yield 34.1 %)

- Mean template reliability: 0.86
- Starting materials: `CN1CCNCC1`, `Cc1ccc(N)cc1NC(=O)OC(C)(C)C`, `Clc1nccc(-c2cccnc2)n1`, `O=C(O)c1ccc(CBr)cc1`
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

| rank | reagent | catalyst | base | solvent | T (C) | t (h) | atmosphere |
|---|---|---|---|---|---|---|---|
| 1 | alkyl halide (1.1 eq) | - | K2CO3 (2 eq) | MeCN or DMF | 50-80 | 4-16 | air |
| 2 | alkyl halide (1.05 eq) | - | NaH (1.2 eq) | DMF or THF | 0 to 25 | 1-6 | N2 |

- Why: Mild inorganic base; KI (0.1 eq) accelerates chlorides through Finkelstein exchange.
- Why: For azole and amide N-H, where carbonate is not basic enough.
- Note: Over-alkylation to the tertiary amine or quaternary salt is the main failure mode; use the amine in excess or go through reductive amination instead.
- Substrate alert: Free carboxylic acid: it will consume amine base and can poison Pd.

Predicted yield: **70 %** (source: reaction-class prior)

- rxn_yields (BERT regression, Buchwald-Hartwig fine-tune): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `CN1CCNCC1`, `O=C(O)c1ccc(CBr)cc1`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `CN1CCNCC1`, `O=C(O)c1ccc(CBr)cc1`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 70 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.

#### Step 2: Amide coupling (acid + amine)

- Reaction SMILES: `CN1CCN(Cc2ccc(C(=O)O)cc2)CC1.Cc1ccc(N)cc1NC(=O)OC(C)(C)C>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1NC(=O)OC(C)(C)C`
- Figure: `route_2/schemes/step_02.png`
- Reaction class: `amide_coupling`; template reliability 0.92
- Chemistry note: Highest-frequency disconnection in medicinal chemistry; robust with HATU/EDC.
- Literature anchor: Brown & Bostrom, J. Med. Chem. 2016, 59, 4443

Recommended conditions (source: knowledge-base):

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

- rxn_yields (BERT regression, Buchwald-Hartwig fine-tune): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `CN1CCN(Cc2ccc(C(=O)O)cc2)CC1`, `Cc1ccc(N)cc1NC(=O)OC(C)(C)C`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `CN1CCN(Cc2ccc(C(=O)O)cc2)CC1`, `Cc1ccc(N)cc1NC(=O)OC(C)(C)C`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 80 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.
    - -5 pp: second free aniline NH2: competing acylation / N-arylation

#### Step 3: Boc deprotection (retro: install Boc)

- Reaction SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1NC(=O)OC(C)(C)C>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`
- Figure: `route_2/schemes/step_03.png`
- Reaction class: `deprotection`; template reliability 0.94
- Chemistry note: TFA/DCM or HCl/dioxane; essentially quantitative.
- Literature anchor: Greene & Wuts, Protective Groups in Organic Synthesis, 5th ed.

Recommended conditions (source: knowledge-base):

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

- rxn_yields (BERT regression, Buchwald-Hartwig fine-tune): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1NC(=O)OC(C)(C)C`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1NC(=O)OC(C)(C)C`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 87 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.
    - -5 pp: second free aniline NH2: competing acylation / N-arylation

#### Step 4: SNAr on chloropyrimidine / chloroazine

- Reaction SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N.Clc1nccc(-c2cccnc2)n1>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`
- Figure: `route_2/schemes/step_04.png`
- Reaction class: `snar`; template reliability 0.88
- Chemistry note: Ring nitrogen activates C2/C4; the workhorse step of 2-anilinopyrimidine kinase inhibitors.
- Literature anchor: Zimmermann et al., Bioorg. Med. Chem. Lett. 1997, 7, 187

Recommended conditions (source: knowledge-base):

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

- rxn_yields (BERT regression, Buchwald-Hartwig fine-tune): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`, `Clc1nccc(-c2cccnc2)n1`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- drfp-xgboost (Buchwald-Hartwig HTE grid): not quoted - 적용범위 밖 — 예측하지 못함. 학습 그리드에 없는 성분이 있다: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N`, `Clc1nccc(-c2cccnc2)n1`. 반응 종류가 같아도 할라이드·리간드·염기·첨가제 구성이 다르면 이 모델의 출력은 외삽이다.
- reaction-class prior: 70 % - Literature-typical isolated yield for this transformation class, adjusted for the functional groups present. It is a prior, not a prediction from the substrate's structure, and should be read as an order-of-magnitude expectation.
    - -5 pp: second free aniline NH2: competing acylation / N-arylation

Overall yield for route 2: **34.1 %**. The overall figure is the product of the per-step estimates. It assumes every step is run and purified separately, with no telescoping and no recycle, so it is a lower bound on what an optimised process would deliver.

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
