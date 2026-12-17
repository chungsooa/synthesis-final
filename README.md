# AI 신약 유기합성학 기말 프로젝트 — 이마티닙

합성 경로·조건·수율을 예측하고 보고서를 쓰는 스킬과, 그 스킬로 만든 보고서다.
대상 물질은 **이마티닙**(`Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`).

## 먼저 볼 것

| | |
|---|---|
| 제출 보고서 | [`report/imatinib-보고서.docx`](report/imatinib-보고서.docx) (20쪽) · [PDF](report/imatinib-보고서.pdf) |
| 스킬 | [`skills/synthesis-route-report/SKILL.md`](skills/synthesis-route-report/SKILL.md) |
| 다시 만드는 전체 절차 | [`report/README.md`](report/README.md) |

## 디렉터리

| 경로 | 내용 |
|---|---|
| `skills/synthesis-route-report/` | 제출 스킬. SKILL.md, 스크립트, 참고 자료 |
| `report/` | 보고서(md·docx·pdf)와 재생성 절차 |
| `runs/imatinib/` | 파이프라인 실행 결과물. 표·그림·숫자의 원본 |
| `imatinib/` | 집 노트북 WSL에서 **실제로 돌린** AiZynth·ASKCOS·Parrot·Yield-BERT 출력 |
| `models/` | 직접 학습·평가한 DRFP+XGBoost 모델과 성능 기록 |
| `docs/` | 실행·실패 기록, 결정성 검증, 하네스 비교 |
| `MOPAC_7_structures/` | 8.2절 검증 패널의 실제 MOPAC 출력 |
| `setup-backup/` | 6개 모델 설치 환경(conda yml, 점검 스크립트) |
| `extra/` | EPI Suite 조회값 |
| `skill-practice/` | 이전 과제의 스킬. 8.4절 하네스 비교의 대조군 |
| `coursework/` | 수업 자료와 다른 주차 과제. **이 과제의 제출물이 아니다** |

## 사용한 모델 6종

| 역할 | 모델 | 이번 실행 |
|---|---|---|
| 경로 탐색 | [AiZynthFinder](https://github.com/MolecularAI/aizynthfinder) | 사용함 |
| 경로 탐색 | [SynthEx](https://github.com/schwallergroup/synthex/tree/submission) | 미수행 (6.2절에 사유) |
| 조건 추천 | [ASKCOSv2 context_recommender](https://gitlab.com/mlpds_mit/askcosv2/context_recommender) | 사용함 |
| 조건 추천 | [Parrot](https://github.com/wangxr0526/Parrot) | 사용함 |
| 수율 예측 | [rxn_yields (Yield-BERT)](https://github.com/rxn4chemistry/rxn_yields) | 사용함 |
| 수율 예측 | [DRFP](https://github.com/reymond-group/drfp) | 사용함 |
