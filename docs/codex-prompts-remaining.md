# Codex에게 시킬 남은 작업 프롬프트

2026-12-15 기준. 이 저장소의 `feature/synthesis-route-report-skill` 브랜치에서
돌지 않은 모델 4종을 노트북에서 돌리기 위한 프롬프트다.

각 프롬프트는 **독립적으로 복사해서 붙여넣을 수 있게** 썼다. Codex는 앞 대화를 모르는
상태로 시작하므로, 필요한 배경이 프롬프트마다 들어 있다.

**순서**: 1 → 2 → 3 → 4 → 5. 2·3·4는 서로 독립이라 순서를 바꿔도 되고,
안 되는 것은 건너뛰어도 5가 돌아간다.

---

## 프롬프트 1 — 환경 구성

```
이 작업은 Windows 노트북의 WSL(Ubuntu)에서 한다.

목표: GitHub 저장소 chungsooa/synthesis-final 의 feature/synthesis-route-report-skill
브랜치를 받아서, 그 안의 합성 경로 예측 파이프라인이 돌아가는 환경을 만든다.

할 일:
1. WSL과 conda(miniforge)가 있는지 확인하고 없으면 설치한다.
2. 저장소를 clone하고 feature/synthesis-route-report-skill 브랜치로 체크아웃한다.
3. setup-backup/env_*.yml 로 conda 환경들을 만든다:
   for y in setup-backup/env_*.yml; do conda env create -f $y; done
   이미 있는 환경은 건너뛴다.
4. 기본 파이프라인이 도는지 확인한다:
   python3 -c "import rdkit, rdchiral, drfp, xgboost, matplotlib, PIL; print('ok')"
   없는 패키지는 pip로 설치한다.
5. 한글 글꼴이 있는지 확인한다. 없으면 fonts-nanum 또는 fonts-wqy-zenhei를 설치한다.
   그림에 한글이 들어가는데 글꼴이 없으면 글자가 네모로 나온다.
6. 회귀 테스트를 돌려 환경이 정상인지 확인한다 (5분쯤 걸린다):
   python3 -W ignore skills/synthesis-route-report/scripts/test_templates.py
   "all checks passed"가 나와야 한다.

규칙:
- 실패하면 원문 오류를 그대로 보고한다. 되는 척하지 않는다.
- 테스트를 건너뛰거나 꺼서 통과시키지 않는다.

끝나면 다음을 보고한다: conda 환경 목록, 6번 테스트의 출력 전문,
실패한 단계가 있으면 그 원문 오류.
```

---

## 프롬프트 2 — AiZynthFinder 가중치 받고 실행

```
작업 디렉터리: synthesis-final 저장소 (feature/synthesis-route-report-skill 브랜치),
WSL(Ubuntu), conda는 ~/miniforge3.

배경: AiZynthFinder 패키지는 설치되지만, 정책망·템플릿·재고 파일은 Zenodo에만 있다.
이전 작업 환경에서는 zenodo.org 가 차단돼 가중치를 못 받았다. 이 노트북에서는 받을 수 있다.

할 일:
1. source ~/miniforge3/etc/profile.d/conda.sh && conda activate aizynth-env
   환경이 없으면 setup-backup/env_aizynth*.yml 로 만들거나
   pip install "aizynthfinder[all]" 로 새로 만든다.
2. download_public_data ~/aizynth_data
   받은 파일 목록과 전체 용량을 보고한다. config.yml 의 경로가 맞는지 확인한다.
3. 아스피린으로 먼저 동작을 확인한다 (이 저장소의
   setup-backup/course-results/결과요약.md 에 예전 결과가 있다. 비교해 볼 것):
   aizynthcli --config ~/aizynth_data/config.yml --smiles "CC(=O)Oc1ccccc1C(=O)O"
4. 이마티닙으로 돌린다. 걸린 시간을 재서 기록한다:
   aizynthcli --config ~/aizynth_data/config.yml \
     --smiles "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1" \
     --output runs/aizynth_imatinib.json.gz
5. 결과를 요약한다: is_solved 여부, 찾은 경로 수, 가장 짧은 경로의 단계 수와 출발물질,
   탐색 소요 시간.

규칙:
- 경로를 못 찾으면 못 찾았다고 보고한다. 지어내지 않는다.
- 설정값(최대 깊이, 반복 횟수 등)을 바꿨으면 무엇을 왜 바꿨는지 적는다.
- 경로를 코드에 하드코딩하지 않는다.

끝나면: 3번과 4번의 터미널 출력 전문, 5번 요약, config.yml 의 절대 경로를 보고한다.
결과 파일은 runs/ 아래에 두고 커밋하지는 않는다 (용량이 클 수 있다).
```

---

## 프롬프트 3 — ASKCOS와 Parrot 가중치 받고 기동

```
작업 디렉터리: synthesis-final 저장소 (feature/synthesis-route-report-skill 브랜치),
WSL(Ubuntu), conda는 ~/miniforge3.

배경: 두 모델 모두 코드는 받았지만 가중치가 Dropbox(ASKCOS)와
Google Drive(Parrot)에만 있어서, 이전 작업 환경에서는 호스트 차단으로 못 받았다.

== ASKCOS context_recommender ==
1. 저장소가 없으면 clone한다:
   git clone https://gitlab.com/mlpds_mit/askcosv2/context_recommender
2. 그 저장소의 README에서 체크포인트 내려받는 방법을 찾아 그대로 따른다.
   Dropbox 링크일 것이다. 받은 파일의 경로와 용량을 기록한다.
3. conda activate context-env 후 서버를 띄운다:
   uvicorn app.main:app --port 9901
   기동에 40초쯤 걸린다. 백그라운드로 띄우고 로그를 파일로 남긴다.
4. 동작을 확인한다. 이마티닙 경로의 SNAr 단계로 질의한다:
   curl -X POST http://127.0.0.1:9901/api/v2/condition/FP \
     -H "Content-Type: application/json" \
     -d '{"smiles":"Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N.Clc1nccc(-c2cccnc2)n1>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1","reagents":[],"n_conditions":3}'
5. 응답을 그대로 보고한다. **온도는 켈빈 단위다.** 섭씨로 바꾼 값도 함께 적되,
   원래 켈빈 값을 반드시 남긴다.

== Parrot ==
6. 저장소가 없으면 clone한다: git clone https://github.com/wangxr0526/Parrot
7. README에서 체크포인트 내려받는 방법을 찾아 따른다. Google Drive 링크일 것이다.
8. conda activate parrot_cpu_env 후 입력 파일을 만들고 추론한다:
   cd ~/Parrot
   python inference.py --config_path configs/config_inference_use_uspto.yaml \
     --input_path <반응SMILES한줄씩.txt> --output_path <결과.csv> \
     --num_workers 2 --inference_batch_size 8 --gpu -1
   입력에 넣을 반응 세 개는 synthesis-final 저장소의
   runs/imatinib/results.json 안 routes[0].steps[*].reaction_smiles 에 있다.
9. 결과 CSV를 보고한다.

규칙:
- 받은 가중치를 저장소에 커밋하지 않는다.
- 돌지 않으면 원문 오류를 그대로 보고한다. 다른 모델로 바꿔 끼우지 않는다.
- 어느 한쪽이 안 돼도 다른 쪽은 계속 진행한다.

끝나면: 각 모델의 가중치 경로, 4번·8번 명령의 출력 전문, 서버 기동 로그,
실패한 것이 있으면 원문 오류를 보고한다.
```

---

## 프롬프트 4 — MOPAC 설치하고 입력 파일 실행

```
작업 디렉터리: synthesis-final 저장소 (feature/synthesis-route-report-skill 브랜치), WSL(Ubuntu).

배경: 이 저장소의 runs/imatinib/mopac/ 에 MOPAC 입력 파일(.mop) 6개가 이미 만들어져 있다.
이전 작업 환경에 MOPAC 실행 파일이 없어서 계산은 못 했다.

할 일:
1. MOPAC를 설치한다. openmopac/mopac 의 공식 릴리스를 쓴다.
   이 저장소의 MOPAC_7_structures/ 아래 .out 파일들은 MOPAC v23.2.5 로 만든 것이니
   가능하면 같은 계열 버전을 쓴다.
2. 설치된 실행 파일의 절대 경로를 확인한다. which mopac
3. 설치가 제대로 됐는지 기존 입력으로 확인한다:
   MOPAC_7_structures/pka_pm6/aspirin_neutral_pka.mop 를 복사해 돌리고,
   같은 디렉터리의 aspirin_neutral_pka.out 와 결과를 비교한다.
   FINAL HEAT OF FORMATION 이 -150.07310 KCAL/MOL 근처로 나와야 한다.
4. 이마티닙 경로의 입력들을 돌린다:
   export MOPAC_EXE=$(which mopac)
   python3 -W ignore skills/synthesis-route-report/scripts/extras/mopac_runner.py \
     --results runs/imatinib/results.json --out runs/imatinib/mopac
5. runs/imatinib/mopac/summary.csv 를 보고한다.

중요한 규칙:
- **pKa는 O–H 자리만 계산한다.** N–H 자리만 있는 분자는 "계산 불가"로 남긴다.
  열역학 순환 같은 방법으로 질소 pKa를 억지로 구하지 않는다.
  (이 저장소에 그렇게 해봤다가 실험값과 크게 어긋난 기록이 남아 있다:
   references/mopac_validation.json 의 벤조카인 항목을 볼 것)
- 계산이 수렴하지 않으면 수렴하지 않았다고 적는다. 값을 지어내지 않는다.
- 각 계산의 COMPUTATION TIME 을 기록한다.

끝나면: MOPAC 버전과 절대 경로, 3번 비교 결과, 5번 CSV 전문,
수렴 실패한 구조가 있으면 어느 것인지 보고한다.
```

---

## 프롬프트 5 — 전체 다시 돌리고 보고서까지 만들기

```
작업 디렉터리: synthesis-final 저장소 (feature/synthesis-route-report-skill 브랜치), WSL(Ubuntu).

목표: 앞 단계에서 받은 모델 가중치를 환경변수로 연결해 파이프라인을 다시 돌리고,
보고서를 docx까지 만든다.

1. 받은 것만 환경변수로 준다. 없는 것은 **빼고 간다.**
   빠진 모델은 파이프라인이 "미실행"으로 기록하고 그대로 진행한다. 그게 정상이다.
   export DRFP_MODEL_DIR=$PWD/models
   export AIZYNTH_CONFIG=~/aizynth_data/config.yml          # 받았으면
   export ASKCOS_CONTEXT_URL=http://127.0.0.1:9901          # 서버가 떠 있으면
   export PARROT_DIR=~/Parrot                               # 받았으면
   export MOPAC_EXE=$(which mopac)                          # 깔았으면
   export RXN_YIELDS_CHECKPOINT=<rxn_yields 체크포인트 경로>  # 있으면

2. R=runs/imatinib; S=skills/synthesis-route-report/scripts
   python3 -W ignore $S/run_pipeline.py \
     --smiles "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1" \
     --name "이마티닙" --out $R --max-depth 7 --max-routes 3 --max-expansions 30000
   python3 -W ignore $S/extras/episuite_estimate.py --results $R/results.json --out $R/episuite
   python3 -W ignore $S/extras/mopac_runner.py      --results $R/results.json --out $R/mopac
   python3 -W ignore $S/extras/accessibility_3d.py  --results $R/results.json --out $R/geometry
   python3 -W ignore $S/figures.py --results $R/results.json \
     --episuite $R/episuite/estimates.json --models models --out $R/figures
   python3 -W ignore $S/make_report.py --results $R/results.json \
     --figures $R/figures/figures.json --models models \
     --out report/imatinib-보고서.scaffold.md

3. 보고서 문장을 Solar Pro 4로 채운다. **API 키는 환경변수로만 넣는다.**
   키를 파일이나 소스 코드나 커밋에 절대 쓰지 않는다. .env 도 만들지 않는다.
   export UPSTAGE_API_KEY=...   (사용자가 직접 입력)
   python3 $S/solar_write.py --in report/imatinib-보고서.scaffold.md \
     --out report/imatinib-보고서.md

4. 숫자 점검. 하나라도 걸리면 고치고 다시 돌린다.
   python3 $S/check_numbers.py --report report/imatinib-보고서.md \
     --results $R/results.json --models models

5. docx로 변환한다. **report/ 디렉터리 안에서** 돌려야 한다.
   cd report
   pandoc -f markdown-implicit_figures imatinib-보고서.md \
     -o imatinib-보고서.docx \
     --reference-doc=../skills/synthesis-route-report/assets/reference.docx \
     --toc --toc-depth=2
   libreoffice --headless --convert-to pdf --outdir . imatinib-보고서.docx
   쪽수를 확인한다. **20쪽을 넘으면 안 된다.**
   -f markdown-implicit_figures 를 빼면 그림 캡션이 두 번 나온다.
   --reference-doc 을 빼면 26쪽이 되어 제한을 넘는다.

6. 결과를 커밋하고 push한다. 커밋하지 말 것: 모델 가중치, API 키가 든 파일,
   .env, 용량 큰 중간 산출물.

절대 하지 말 것:
- **보고서 .md 나 .docx 를 손으로 고치지 않는다.** 문장이 어색하면
  skills/synthesis-route-report/references/writing_style.md 를 고치고 3번부터 다시 돌린다.
  이 과제는 그 경로로 글이 바뀌는지를 채점한다.
- 돌지 않은 모델을 돌았다고 쓰지 않는다.
- 모델이 "예측하지 못함"이라고 한 자리를 숫자로 바꾸지 않는다.
- 숫자를 지어내지 않는다. 모르면 "미확인"이라고 쓴다.

끝나면: 2번에서 실제로 실행된 모델 목록, 보고서 쪽수, 4번 점검 결과,
docs/failures.md 에 새로 기록된 내용, push한 커밋 해시를 보고한다.
```

---

## Codex로 안 되는 것

**SynthEx**는 가중치 문제가 아니다. 코드에 Gemini 클라이언트만 있어서
`GEMINI_API_KEY`가 있어야 실제 분자를 돌릴 수 있다. Upstage 키로는 안 된다.
Codex에게 "Solar로 바꿔 끼우라"고 시키면 어댑터를 새로 쓰려 들 텐데,
그건 이 과제의 범위를 넘는다. 키를 만들지 않을 거면
"설치·오프라인 데모·스키마 검증까지 통과했으나 실제 분자에는 실패"로 남긴다.
그 기록 자체가 보고서 요구사항이다.
