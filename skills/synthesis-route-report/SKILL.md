---
name: synthesis-route-report
description: 물질 정보(이름 또는 SMILES)를 받아 합성 경로·합성 조건·산출율을 예측하고, 트리형 구조 이미지와 근거 표가 들어간 한국어 합성 보고서(docx)를 작성한다. 합성, 역합성, retrosynthesis, 합성경로, 반응조건, 수율, AiZynthFinder, SynthEx, ASKCOS, Parrot, rxn_yields, DRFP 중 하나라도 언급되면 이 스킬을 사용한다.
---

# 합성 경로 예측 및 보고서 작성 스킬

물질 하나를 받아 다음 다섯 가지를 만든다.

1. 역합성 경로 — 어떤 출발물질에서 몇 단계로 만드는가
2. 각 단계의 합성 조건 — 시약·촉매·리간드·염기·용매·온도·시간
3. 각 단계와 전체의 예상 산출율 — **적용범위 판정을 통과한 것만**
4. 트리형 경로도와 근거 그림 6종
5. 위를 묶은 한국어 보고서 (Markdown → docx)

## 지켜야 하는 원칙

이 다섯 가지는 다른 모든 지시에 우선한다.

1. **숫자에는 출처가 붙는다.** 모든 수치는 `모델 예측(적용범위 내)`, `반응 클래스 문헌 전형값`,
   `문헌 보고값`, `추정값` 중 하나로 표시한다. 출처를 댈 수 없는 문장은 보고서에서 **뺀다**.
2. **성능 숫자에는 자료와 split을 함께 쓴다.** 이 과제에는 서로 다른 자료에서 나온 성능 숫자가
   섞여 있다. 자료 이름 없이 숫자만 적으면 안 된다. 자세한 것은 6절.
3. **모르는 값은 "미확인"이라고 쓴다.** 지어내지 않는다.
4. **실패는 `docs/failures.md`에 기록한다.** 모델을 자동으로 바꿔 끼우거나 조용히 재시도해서
   실패를 가리지 않는다. 돌지 않은 모델은 "돌지 않았다"고 쓴다.
5. **경로는 설정으로 받는다.** 체크포인트·서버 주소·실행 파일 경로는 환경변수로 받는다.
   코드와 이 파일에 하드코딩하지 않는다. **API 키는 환경변수로만 받는다. 채팅, 이 파일,
   `.env`, 저장소에 키를 쓰지 않는다.**

## 보고서 문장을 고치는 방법 — 중요

보고서 글이 어색하면 **보고서 파일을 손으로 고치지 않는다.**
`references/writing_style.md`를 고치고 보고서를 다시 생성한다.
이 과제는 "스킬을 고쳐서 글이 바뀌는가"로 재현성을 채점한다.
생성된 `.md`나 `.docx`를 직접 편집하면 그 점수를 잃는다.

---

## 0. 실행 환경 확인

```bash
python3 -c "import rdkit, rdchiral, drfp, xgboost, matplotlib, PIL; print('ok')"
```

`ok`가 나오면 1절로 간다. 아니면 설치한다. 모델 가중치 내려받기는 필요 없다.

```bash
pip install rdkit rdchiral drfp xgboost scikit-learn matplotlib pillow openpyxl
```

그림에 한글이 들어가므로 한글 글꼴이 있어야 한다. 없으면 글자가 네모로 나온다.
`fonts-nanum`, `fonts-wqy-zenhei`, Windows의 맑은 고딕 중 아무거나 있으면 된다.
`scripts/figures.py`가 글꼴을 못 찾으면 경고를 내고, 그 경고는 무시하면 안 된다.

Python 자체가 없으면 **거기서 멈춘다.** 경로를 지어내지 않는다.
"Python 미설치로 파이프라인 미실행"을 `docs/failures.md`에 적고 8절 형식을 따른다.

---

## 1. 입력 받기

- **필수**: 물질 이름 또는 SMILES 중 하나
- 선택: CAS 번호, 제약 조건(단계 수 상한, 경유할 출발물질, 피해야 할 시약)

이름만 있고 SMILES를 모르면 웹 검색으로 확보한다. 확보하지 못하면 중단하고 그 사실을 기록한다.
**SMILES를 추측해서 만들지 않는다.** 틀린 SMILES는 보고서 전체를 틀리게 만든다.

---

## 2. 파이프라인 실행

### 2.1 경로·조건·산출율

```bash
cd <저장소 루트>
python3 -W ignore skills/synthesis-route-report/scripts/run_pipeline.py \
  --smiles "<SMILES>" \
  --name "<물질명>" \
  --out runs/<물질slug> \
  --max-depth 6 --max-routes 3
```

고리가 4개 이상이거나 입체중심이 2개 이상인 분자는
`--max-depth 7 --max-expansions 30000`을 쓴다. 한 분자에 수 초에서 수 분이 걸린다.

#### 실제 모델을 이미 돌렸다면 — `--measured`

AiZynthFinder·ASKCOS·Parrot·Yield-BERT를 다른 기계에서 돌리고 출력을 저장해 두었다면
`--measured <디렉터리>`로 넘긴다. **그 결과가 경로 1이 되고, 내장 템플릿 플래너의 경로는
2번 이하로 내려가 대조군이 된다.** 두 쪽은 합치지 않는다.

```bash
python3 -W ignore skills/synthesis-route-report/scripts/run_pipeline.py \
  --smiles "<SMILES>" --name "<물질명>" --out runs/<물질slug> \
  --max-depth 7 --max-routes 3 --max-expansions 30000 \
  --measured imatinib
```

**`--measured`로 돌리면 모델을 띄우지 않아도 같은 보고서가 나온다.** 경로·조건·수율
판정은 그 디렉터리에 저장된 출력(`raw/`, `askcos_raw.json`, `parrot_raw.csv`,
`yield_raw.json`)을 읽어서 쓰고, 새로 호출하지 않는다. 그래서 AiZynthFinder도 ASKCOS
서버도 Parrot 체크포인트도 없는 기계에서 이 저장소만 받아 재현할 수 있다. 같은 실행에서
직접 계산하는 것은 DRFP 적용범위 판정(`models/`의 학습된 모델)과 8장의 추가 분석뿐이다.
모델을 **새로** 돌려 다른 물질에 적용하려면 `--measured` 없이 2.1절대로 환경변수를 준다.

그 디렉터리에 있어야 하는 파일은 다음과 같다. 이마티닙 실행본이 저장소의 `imatinib/`에
그대로 들어 있으니 형식은 그것을 보면 된다.

| 파일 | 무엇 |
|---|---|
| `route_reactions.json` | AiZynth 트리에서 뽑은 단계별 정방향 반응 (`extract_route.py`가 만든다) |
| `aizynth_run_record.json` | 탐색 통계. 원본 파일에서 다시 셀 수 있는 값과 실행 기록에서 옮긴 값을 나눠 적는다 |
| `raw/aizynth_imatinib.json.gz` | AiZynth 원본 출력 |
| `raw/askcos_raw.json` | 단계별 `POST /api/v2/condition/FP` 응답 |
| `raw/parrot_raw.csv` | Parrot `inference.py` 출력 |
| `raw/yieldbert_route_results.json` | Yield-BERT 결과. 단계마다 `applicable_as_yield_prediction`과 사유가 있어야 한다 |

**함정 세 가지.** AiZynth 출력은 이름이 `.json.gz`여도 압축되어 있지 않을 수 있다.
ASKCOS의 온도는 켈빈이고 `amt`에는 단위가 없다. Parrot은 온도를 내지 않고 염기 전용 열도
없다. 이 셋은 `real/measured_run.py`가 처리하며, 모르는 값은 "미확인"이나 "미출력"으로
남긴다. 채워 넣지 않는다.

AiZynthFinder가 반응군을 `0.0 Unrecognized`로 돌려주면, 이 스킬이 변환을 읽고 붙인
분류를 쓰되 **AiZynthFinder가 그렇게 말한 것처럼 적지 않는다.** 보고서 표에 두 값을
나란히 싣는다.

외부 모델을 쓰려면 실행 전에 환경변수를 준다. 없으면 그 모델은 "미실행"으로 기록된다.

| 환경변수 | 무엇을 가리키는가 |
|---|---|
| `AIZYNTH_CONFIG` | AiZynthFinder `config.yml` 경로 |
| `AIZYNTH_STOCK` | 실제 재고 파일 (없으면 내장 휴리스틱 재고) |
| `ASKCOS_CONTEXT_URL` | 기동한 context_recommender 주소 (예: `http://127.0.0.1:9901`) |
| `PARROT_DIR` | Parrot 저장소 루트 |
| `RXN_YIELDS_CHECKPOINT` | 미세조정된 BERT 체크포인트 디렉터리 |
| `DRFP_MODEL_DIR` | 학습된 DRFP 모델 디렉터리 (기본값 `models/`) |
| `GEMINI_API_KEY` | SynthEx용. **값을 저장소나 대화에 쓰지 않는다.** |
| `FAILURES_MD` | 실패 기록 파일 (기본값 `docs/failures.md`) |

**ASKCOS를 띄우는 방법은 둘 중 아무거나 된다.** 이 스킬은 HTTP로만 이야기하므로
`ASKCOS_CONTEXT_URL`이 `POST /api/v2/condition/FP`에 응답하기만 하면 설치 방법을
가리지 않는다.

1. **공식 Docker 스택** — `askcosv2` 배포본의 `docker compose up`으로 띄운다. 수업에서
   쓴 방법이고, 게이트웨이가 붙은 주소(예: `http://localhost/api/v2/condition/FP`)를
   그대로 쓰면 된다.
2. **WSL에서 uvicorn 직접 실행** — `context_recommender` 저장소만 받아
   `uvicorn app.main:app --port 9901`로 띄운다. Docker가 없는 환경에서 쓴 방법이고,
   이 보고서의 조건 값은 이렇게 띄운 서버에서 받았다.

둘 중 무엇으로 띄웠는지는 결과를 바꾸지 않지만, 보고서 6.2절에는 실제로 쓴 쪽을 적는다.

### 2.2 추가 분석 — 가산점 항목

네 가지 모두 독립 실행이고, 결과는 보고서 8장으로 들어간다.

```bash
R=runs/<물질slug>
# 끓는점·녹는점 추정 (EPI Suite MPBPWIN 대체) → 반응 온도에서의 상태 판정
python3 -W ignore skills/synthesis-route-report/scripts/extras/episuite_estimate.py \
  --results $R/results.json --out $R/episuite
# MOPAC PM6 입력 생성, MOPAC이 있으면 실행까지
python3 -W ignore skills/synthesis-route-report/scripts/extras/mopac_runner.py \
  --results $R/results.json --out $R/mopac
# 3D 구조 + 반응점 상대 접근성 (Jmol / DS Visualizer로 열 .sdf 포함)
python3 -W ignore skills/synthesis-route-report/scripts/extras/accessibility_3d.py \
  --results $R/results.json --out $R/geometry
# RXNMapper 원자매핑 → 단계별 매핑 신뢰도와 결합이 바뀐 원자
python3 -W ignore skills/synthesis-route-report/scripts/extras/atom_mapping.py \
  --results $R/results.json --out $R/mapping
```

MOPAC 실행 파일은 `MOPAC_EXE` 환경변수로 받는다. 비워 두면 `PATH`에서 `mopac`을
찾고, 그것도 없으면 입력 파일만 만들고 "MOPAC 미설치로 계산 미수행"으로 기록한다.
conda로 넣는 것이 가장 간단하다.

```bash
conda install -c conda-forge mopac        # 23.2.x
export MOPAC_EXE=$(which mopac)           # conda 환경 안에서는 생략해도 된다
```

conda를 쓸 수 없으면 conda-forge 패키지(`linux-64/mopac-<버전>.conda`)를 받아 풀고
`bin/mopac`을 가리켜도 된다. 그때는 같은 패키지의 `lib/`를 `LD_LIBRARY_PATH`에 넣는다.
버전은 `.out` 머리말에서 읽어 `summary.json`의 `mopac_version`에 남기므로, 표의 숫자와
버전이 따로 놀 수 없다. 원자매핑은 `pip install "rxnmapper[rdkit]"`가
필요하고, 없으면 `atom_mapping.json`에 "미실행"과 사유만 남는다.

### 2.3 근거 그림

```bash
python3 -W ignore skills/synthesis-route-report/scripts/figures.py \
  --results $R/results.json \
  --episuite $R/episuite/estimates.json \
  --mopac $R/mopac/summary.json \
  --models models \
  --out $R/figures
```

`--episuite`와 `--mopac`은 그 단계를 돌렸을 때만 주면 되고, 없으면 그 그림만 빠진다.
그림은 최대 9종이 나온다. 각 그림의 캡션은 `$R/figures/figures.json`에 들어 있고,
**캡션을 그대로 보고서에 쓴다.** 캡션에 근거가 적혀 있기 때문이다.

| 그림 | 무엇을 보여주는가 |
|---|---|
| `engine_status.png` | 모델 6종이 돌았는지, 안 돌았으면 왜 안 돌았는지 |
| `yield_vs_literature_routeN.png` | 단계별 예측 수율과 문헌 수율 |
| `applicability_routeN.png` | 단계별 적용범위 판정과 유사도 |
| `temperature_vs_phase_routeN.png` | 권장 반응온도와 각 화학종의 추정 녹는점·끓는점 |
| `model_benchmarks.png` | 자료별 모델 성능 (자료 이름을 막대마다 붙인다) |
| `parity_heldout.png` | held-out 1,187건의 측정 수율 대 예측 수율 |
| `input_sensitivity.png` | 같은 반응을 네 가지로 적었을 때의 예측 차이 |
| `condition_agreement_routeN.png` | 조건 모형 둘이 겹치는 성분과 겹치지 않는 성분 |
| `mopac_frontier.png` | PM6 HOMO·LUMO와 그 간격 (8.2절) |
| `accessibility_controls.png` | 상대 노출도 지표의 대조군 — 무엇을 잡아내는가 (8.3절) |

### 2.4 보고서 뼈대 생성

```bash
python3 -W ignore skills/synthesis-route-report/scripts/make_report.py \
  --results $R/results.json \
  --figures $R/figures/figures.json \
  --out report/<물질slug>-보고서.md
```

표·그림·출처 표기는 이 스크립트가 결정적으로 만든다. 사람이나 모델이 바꾸지 않는다.
문장이 들어갈 자리는 `> **[WRITE n]** 힌트 …` 한 줄로 비어 있다. 5절에서 채운다.

### 2.5 산출물

| 파일 | 내용 |
|---|---|
| `$R/evidence.md` | **보고서를 쓸 때 읽어야 하는 파일.** 모든 결과가 출처와 함께 있다 |
| `$R/results.json` | 같은 내용의 기계 판독용 JSON |
| `$R/route_N/schemes/route_tree.png` | **트리형 경로도** (목표 분자 위, 전구체 아래, 화살표에 조건·수율) |
| `$R/route_N/schemes/step_XX.png` | 단계별 반응식 |
| `$R/route_N/structures/*.png` | 목적물·출발물질 구조 |
| `$R/figures/*.png` | 2.3절의 근거 그림 |
| `$R/run_log.txt` | 어떤 엔진이 돌았고 무엇이 건너뛰어졌는지 |
| `docs/failures.md` | 실패 기록 (파이프라인이 자동으로 덧붙인다) |

---

## 3. 어떤 모델이 무엇을 담당하는가

6개 공개 모델을 쓴다. 설치되어 있으면 쓰고, 없으면 내장 엔진이 자리를 메우되
**무엇이 대체되었는지 보고서와 `docs/failures.md`에 명시한다.**

| 역할 | 모델 | GitHub / GitLab |
|---|---|---|
| 합성 경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder |
| 합성 경로 | SynthEx | https://github.com/schwallergroup/synthex/tree/submission |
| 합성 경로 | 내장 템플릿 플래너 | `scripts/retro/planner.py` (템플릿 48종 / 반응군 35종) |
| 합성 조건 | ASKCOSv2 context_recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| 합성 조건 | Parrot | https://github.com/wangxr0526/Parrot |
| 합성 조건 | 내장 지식베이스 | `scripts/conditions/rules.py` (반응군 35종, 템플릿 100% 커버) |
| 산출율 | rxn_yields (Yield-BERT) | https://github.com/rxn4chemistry/rxn_yields |
| 산출율 | DRFP | https://github.com/reymond-group/drfp |
| 산출율 | 반응 클래스 전형값 | `scripts/yields/predict.py` (적용범위 밖일 때만) |

### 검증된 호출 경로 (WSL — 학교 PC와 집 노트북 양쪽에서 확인)

`source ~/miniforge3/etc/profile.d/conda.sh`로 conda를 먼저 띄운다.
아래는 `setup-backup/test_all.sh`로 확인된 명령이다. 경로는 환경에 맞게 바꾼다.

| 모델 | 환경 | 명령 |
|---|---|---|
| AiZynthFinder | `aizynth-env` | `aizynthcli --config ~/aizynth_data/config.yml --smiles "<SMILES>"` |
| Parrot | `parrot_cpu_env` | `cd ~/Parrot && python inference.py --config_path configs/config_inference_use_uspto.yaml --input_path <in.txt> --output_path <out.csv> --num_workers 2 --inference_batch_size 8 --gpu -1` |
| ASKCOS | `context-env` | `uvicorn app.main:app --port 9901` (기동 약 40초) 후 `POST /api/v2/condition/FP` 에 `{"smiles": ..., "reagents": [], "n_conditions": 3}` |
| Yield-BERT | `yields` | `~/rxn_yields`, 체크포인트 `trained_models/buchwald_hartwig/FullCV_01_split_2768/...` |
| DRFP | `drfp-env` | `DrfpEncoder.encode(rxns, n_folded_length=2048, radius=3)` |
| SynthEx | `~/synthex/.venv` | `uv run synthex ...` — Gemini 클라이언트만 있다 |

**ASKCOS의 온도는 켈빈이다.** 보고서에 쓸 때 `°C = K − 273.15`로 바꾸고,
바꿨다는 사실을 각주로 남긴다.

**SynthEx는 코드에 Gemini 클라이언트만 있다.** Solar Pro 4로 돌리려면 어댑터가 필요하다.
키가 없거나 어댑터가 없으면 "사용했으나 실패"와 사유를 보고서에 쓴다. 그것이 요구사항이다.

각 모델의 설치 명령, 검증 기록, 실패 사유는 `references/models.md`에 있다.
외부 모델을 건드리기 전에 **그 파일을 먼저 읽는다.**
실제로 설치하며 막혔던 지점과 푼 방법은 `docs/failures.md`의 날짜별 기록에 있다.
AiZynthFinder는 기본 설치가 numpy 1.26.4와 충돌하므로 `pyarrow==18.1.0`,
`dask==2026.8.0`으로 맞춰야 풀린다.

**Yield-BERT는 입력 SMILES의 성분 순서에 민감하다.** 적용범위 안의 같은 반응을 성분
순서만 바꿔 넣으면 예측값이 6 %p 넘게 움직인다 (`references/input_sensitivity.json`).
입력은 원 논문 `generate_buchwald_hartwig_rxns`가 만드는 순서를 유지한다.

---

## 4. 산출율 적용 판정 — 가장 많이 틀리는 곳

수율 모델은 학습한 반응 공간 안에서만 쓸 수 있다.
**"반응군이 같다"는 것만으로는 부족하다.**

판정은 두 조건을 **모두** 만족해야 통과한다.

1. **성분 구성 일치** — 반응물 쪽의 모든 성분(아릴 할라이드·아민·촉매·리간드·염기·첨가제)이
   학습 그리드 어휘에 있어야 한다.
2. **유사도 기준 통과** — 학습 반응과의 최대 DRFP Tanimoto 유사도가 0.40 이상이어야 한다.

하나라도 어긋나면 출력은 숫자가 아니라 **"예측하지 못함"**이다.
그 자리에는 반응 클래스 문헌 전형값을 쓰되, 전형값이라고 분명히 밝힌다.

판정은 `scripts/yields/domain.py`가 하고, 결과는 `results.json`의 각 단계 `applicability`에 있다.
`applicability_routeN.png`가 같은 내용을 그림으로 보여준다.

예: 이마티닙의 아마이드 결합 단계는 Buchwald–Hartwig 모델의 적용범위 밖이다.
반응군이 아예 다르고, 설령 C–N 결합 단계라 해도 할라이드와 리간드 구성이
학습 그리드와 다르면 그 출력은 외삽이다.

각 모델의 학습 범위:

- **Yield-BERT**: Buchwald–Hartwig HTE 자료로 미세조정
- **DRFP + XGBoost**: 같은 Buchwald–Hartwig HTE 자료로 이 과제에서 학습
- **DRFP + RandomForest**: AstraZeneca ELN 실험 기록 (수업 자료)

---

## 5. 보고서 작성

`$R/evidence.md`와 `$R/figures/figures.json`을 처음부터 끝까지 읽는다.
그다음 2.4절이 만든 뼈대의 `> **[WRITE n]** …` 자리를 채운다.

**자리 표시 줄은 지운다.** 각 자리는 이렇게 생긴 한 줄이다.

```
> **[WRITE 7]** 위 표를 해설. …  ← 이 줄 전체를 본문 문장으로 바꾼다. 줄을 남기지 않는다.
```

줄 전체를 지우고 그 자리에 본문을 써 넣는다. 아래에 문장만 덧붙이고 줄을 남기면
안 된다. 완성된 파일에 `[WRITE`, `[작성 필요]`, `<!--`, `-->`가 하나라도 남아
있으면 재현에 실패한 것이다.

**자리 표시 밖의 줄은 고치지 않는다.** 뼈대에서 `> **[WRITE n]**` 줄이 아닌
모든 줄은 코드가 만든 것이다. 어조가 달라 보여도, 번역하고 싶어도, 그대로 둔다.
4차 실행에서 작성 모델이 "모델 수율이 없다"를 "있다"로 바꿔 사실을 뒤집은 적이
있다. 숫자가 그대로라 `check_numbers.py`는 잡지 못하므로 아래를 함께 돌린다.

```bash
python3 scripts/check_generated.py --scaffold report/<물질slug>-보고서.scaffold.md \
  --report report/<물질slug>-보고서.md
```

"통과. 생성된 줄이 모두 그대로 있다."가 나와야 한다. 걸리면 `--fix`로 뼈대의
줄을 되돌린다. 보고서를 손으로 고치지 않는다.

**뼈대도 고치지 않는다.** 7차 실행에서 작성 모델이 8.2절 MOPAC 표의 한 칸을
뼈대 쪽에서 옛 문구로 되돌려 자기 보고서와 맞춰 놓은 적이 있다. 기준이 되는
파일을 고치면 대조는 아무것도 확인하지 못한다. 그래서 `make_report.py`는 뼈대와
함께 `<뼈대>.sha256`을 쓰고, `check_generated.py`는 보고서를 보기 전에 뼈대가 그
지문과 같은지부터 확인한다. 다르면 대조하지 않고 실패한다. 작성 모델이 쓰는 파일은
보고서 하나뿐이고, 뼈대·근거 파일·스킬은 읽기만 한다.

**실행 결과와 반대로 쓰지 않는다.** 4차 실행은 "적용범위 **안**이라 모델 수율을
비교할 수 없다"고 썼다. 사실은 적용범위 밖이라 모델 수율이 아예 없는 것이고,
원인과 결과가 뒤집혔다. 숫자도 생성 줄도 건드리지 않아 앞의 두 검사는 통과한다.

```bash
python3 scripts/check_claims.py --report report/<물질slug>-보고서.md \
  --results $R/results.json
```

**숫자는 뼈대에 적힌 그대로 옮긴다.** 반올림, 자릿수 변경, 범위 표기 변경, 단위
변환, 평균·합·곱으로 새 숫자 만들기 모두 금지다. `48.0 (321.11 K)`는 그대로 쓴다.

**문장을 다 채우면 머리말을 고친다.** 뼈대의 '문장 작성' 줄은 아직 초안이라고
말하고 있으므로, 실제로 쓴 모델과 하네스와 시각을 코드로 찍는다. 이 줄은 읽는
사람이 "어느 모델이 이 보고서를 썼는가"를 확인하는 자리이므로 직접 쓰지 않는다.

```bash
python3 scripts/stamp_writer.py --report report/<물질slug>-보고서.md \
  --model "Solar Pro 4" --harness "opencode 2.6.1"
```

`scripts/solar_write.py`로 채웠다면 그 스크립트가 알아서 찍으므로 따로 돌리지
않아도 된다.

문장을 채운 뒤 검사한다. 두 가지를 모두 통과해야 한다.

```bash
python3 scripts/check_numbers.py --report report/<물질slug>-보고서.md \
  --results $R/results.json --models models \
  --scaffold report/<물질slug>-보고서.scaffold.md
```

"통과. 보고서의 모든 숫자가 근거 파일에서 확인되고, 작성 지시문이 본문에 남아
있지 않다."가 나와야 한다.

#### 3D 뷰어 화면을 8.3절에 넣기

`extras/accessibility_3d.py`가 쓰는 `$R/geometry/*.sdf`는 **표의 SASA를 잰 바로 그
입체배좌**다(ETKDGv3 고정 시드 + MMFF). 파일 안에 `reactive_atom_label`(예: `N6`),
`reactive_atom_number_1based`, `relative_accessibility`가 속성으로 들어 있다. Jmol이나
Discovery Studio Visualizer로 열어 그 원자를 표시한 화면을 캡처한 뒤, 저장소의
`extra/dsv_captures.json`에 선언하면 보고서 8.3절에 그림으로 들어간다.

```json
{"captures": [
  {"file": "extra/dsv/route1_step2_nucleophile.png",
   "sdf": "route1_step2_nucleophile.sdf",
   "program": "Discovery Studio Visualizer 2024",
   "display": "반응점 질소만 spacefill, 나머지는 stick",
   "source": "직접 캡처"}
]}
```

캡션은 선언과 측정 결과(`geometry/accessibility.json`)에서 코드가 만든다. 선언에 없는
캡처나 파일이 없는 캡처는 그냥 빠진다.

#### 하네스를 바꿔 다시 쓰게 했을 때

같은 뼈대를 다른 하네스(opencode, Codex 등)로 채웠으면 **제출본을 덮어쓰지 말고**
`report/<물질slug>-보고서.<하네스>.md`로 저장한 뒤 둘을 비교한다.

```bash
python3 scripts/compare_writers.py \
  --scaffold report/<물질slug>-보고서.scaffold.md \
  --a report/<물질slug>-보고서.md        --label-a "Solar Pro 4" \
  --b report/<물질slug>-보고서.codex.md  --label-b "Codex"
```

생성 줄(표·캡션·숫자)이 둘 다 뼈대와 같으면 통과한다. 그것이 8.5절의 주장
"표와 숫자는 하네스가 달라도 같다"의 근거다. 회차는 `docs/harness_runs.json`에 한 줄씩
적고(`harness`, `model`, `run`, `date`, `time`, `machine`, `result`), 8.5절 표는
그 파일에서 만들어진다. `result` 문구에 `[WRITE`를 넣지 않는다 — 검사기가 지시문으로 읽는다.

**세 검사를 모두 통과해야 제출본이다.** `check_numbers.py`는 숫자를,
`check_generated.py`는 자리 밖 줄을, `check_claims.py`는 결과와 어긋나는 주장을 본다.
셋이 보는 것이 서로 다르므로 하나로 대신할 수 없다.

- 목차와 각 절의 내용: `references/report_template.md`
- 문체 규칙: `references/writing_style.md` — **읽고 그대로 따른다**
- 문헌 수율과 출처: `references/literature_yields.json`

### 제출 형식

**Word(docx)로 낸다.** 교수님이 특정 문장에 메모를 달기 때문이다. **20쪽을 넘기지 않는다.**

**`report/` 디렉터리 안에서** 실행한다. 이미지 경로가 그 기준이다.

```bash
cd report
pandoc -f markdown-implicit_figures <물질slug>-보고서.md \
  -o <물질slug>-보고서.docx \
  --reference-doc=../skills/synthesis-route-report/assets/reference.docx
libreoffice --headless --convert-to pdf --outdir . <물질slug>-보고서.docx
```

`-f markdown-implicit_figures`를 빼면 그림 캡션이 두 번 나온다.
`--reference-doc`을 빼면 여백과 글자 크기가 커져 20쪽을 넘는다.
`--toc`는 쓰지 않는다. pandoc 목차는 Word가 열 때만 채워지고 PDF에는 빈 제목만 남는다.

### 쪽수가 20을 넘었을 때

작성 모델은 돌릴 때마다 문장 길이가 달라진다. 같은 뼈대라도 문장이 길게
나온 회차는 21쪽이 될 수 있다. **변환한 뒤 반드시 쪽수를 센다.**

```bash
pdfinfo <물질slug>-보고서.pdf | grep Pages
```

21쪽 이상이면 **보고서 문장을 손으로 줄이지 않는다.** 그림 폭을 줄인다.
폭은 `make_report.py`가 찍는 값이므로 보고서가 아니라 **뼈대를 다시 만들어서**
줄이고, 보고서의 폭 줄은 `check_generated.py --fix`로 맞춘다. 보고서를 직접 고치면
뼈대와 어긋나 그 검사가 실패한다.

```bash
# 그림 폭을 모두 2 %p 줄인 뼈대를 다시 만든다
python3 $S/make_report.py --results $R/results.json \
  --figures $R/figures/figures.json --models models --width-delta -2 \
  --out report/<물질slug>-보고서.scaffold.md
# 보고서의 폭 줄만 그 값으로 맞춘다 (문장은 건드리지 않는다)
python3 $S/check_generated.py --scaffold report/<물질slug>-보고서.scaffold.md \
  --report report/<물질slug>-보고서.md --fix
```

줄인 뒤 다시 변환하고 쪽수를 센다. 20쪽이 될 때까지 2 %p씩 키워 가며 되풀이한다.
작은 값부터 시도해 **그림을 가능한 한 크게 둔다.** 폭은 40 % 아래로 내려가지 않는다
(그 아래에서는 구조식의 원자 라벨이 뭉개진다). 문장을 다시 생성할 필요는 없다.

PDF가 추가로 필요하면 `libreoffice --headless --convert-to pdf <파일>.docx`를 쓴다.

이미지는 `runs/<물질slug>/` 기준 상대 경로로 참조한다.
위의 `cd`와 `--resource-path`가 그 경로를 맞춰 준다.

```markdown
![그림 2. 경로 1의 역합성 트리](route_1/schemes/route_tree.png)
```

### 보고서 구성

1. 물질 선정 이유
2. 사용한 모델과 실행 환경
3. 합성 경로 — **트리형 경로도가 주 그림이다**
4. 합성 조건
5. 산출율 — 적용범위 판정을 같이 싣는다
6. 모델 성능과 한계 — 실패 사례를 반드시 포함
7. 결론
8. **추가 분석 (가산점)** — 8.1 EPI Suite, 8.2 MOPAC, 8.3 3D 접근성, 8.4 하네스 비교
   **가산점은 맨 아래 8장에 모은다.** 본문에 섞지 않는다.

---

## 6. 성능 숫자를 쓸 때의 규칙

이 과제에는 서로 다른 자료에서 나온 성능 숫자가 섞여 있다.
**자료와 split을 붙이지 않은 성능 숫자는 쓰지 않는다.**

| 모델 | 자료 | split | 성능 |
|---|---|---|---|
| DRFP + XGBoost | Buchwald–Hartwig HTE (Dreher & Doyle) | FullCV_01 held-out 1,187건 | R² 0.9492, RMSE 6.216%, MAE 4.150% |
| Yield-BERT | 같은 자료, 같은 split | FullCV_01 held-out 1,187건 | R² 0.9483, RMSE 6.270, MAE 4.207 |
| DRFP + RandomForest | AstraZeneca ELN 실험 기록 | held-out | R² 0.2315, MAE 20.80 (기준선 MAE 26.36) |

위 두 줄과 셋째 줄은 **다른 자료다.** 나란히 놓고 모델의 우열을 말하면 안 된다.
HTE 평판 자료는 성분 격자가 고르고 측정이 한 실험실에서 나와 쉽고,
ELN 기록은 조건이 제각각이라 어렵다. 이 대비 자체를 한계 분석에 쓴다.

산출율 출처 표기는 이렇게 쓴다.

| `results.json`의 `headline_source` | 보고서 표기 |
|---|---|
| `drfp-xgboost (...)` | "DRFP + XGBoost 예측 (B-H HTE FullCV_01 held-out 기준 RMSE 6.2%)" |
| `rxn_yields` | "Yield-BERT 예측 (B-H HTE 미세조정)" |
| `reaction-class prior` | "반응 클래스 문헌 전형값 — 이 기질에 대한 예측이 아니다" |
| 적용범위 밖 | "예측하지 못함" + 사유 |

조건 숫자(온도·당량·시간)는 지식베이스 출처이므로 "문헌 전형 조건"으로 쓴다.
실측값인 것처럼 쓰지 않는다.

### 내보내기 전 숫자 점검

```bash
python3 skills/synthesis-route-report/scripts/check_numbers.py \
  --report report/<물질slug>-보고서.md --results $R/results.json
```

보고서에 있는데 근거 파일에 없는 숫자, 자료 이름 없이 쓴 성능 숫자를 찾아낸다.
하나라도 걸리면 고친 뒤에 docx로 바꾼다.

---

## 7. 추가 분석 읽는 법

- **EPI Suite 대체 (8.1)** — Joback 기여도법(끓는점)과 Stein-Brown 보정(녹는점).
  EPI Suite 자체가 아니라 **대체 추정**이다. 12종 대조군에서 끓는점 MAE 13.9°C,
  녹는점 MAE 28.7°C였다. 큰 분자에서는 외삽이고, 녹는점이 끓는점보다 높게 나오는
  모순이 생기기도 한다. 그런 행은 "추정 실패"로 적고 쓰지 않는다.
- **MOPAC PM6 (8.2)** — pKa는 **O–H 자리만** 계산한다. N–H 자리는 "계산 불가"로 적는다.
  이마티닙에는 O–H가 없으므로 이마티닙 본체의 pKa는 계산 불가다. 그 사실을 그대로 쓴다.
- **3D 접근성 (8.3)** — 절대 SASA 비율은 뜻이 없다. 같은 자리를 가진 기준 분자의 SASA로
  나눈 **상대 접근성**을 쓴다. 0.90 이상 노출, 0.70 미만 가려짐으로 읽는다.
- **하네스 비교 (8.4)** — 같은 SKILL.md를 다른 하네스에 물려 결과가 어떻게 달라지는지 적는다.
  실제로 돌린 하네스만 쓴다. 돌리지 않은 하네스를 추측으로 채우지 않는다.

---

## 8. 실패했을 때

실패는 숨기지 않는다. 이 과제에서 실패 보고는 점수다.

**경로를 못 찾았을 때**: `evidence.md`에 "no route found"가 나온다. 그대로 쓴다.
탐색 설정(최대 깊이, 확장 횟수, 템플릿 수)과 왜 어려운 분자인지를 함께 적는다.
**경로를 지어내지 않는다.**

**외부 모델이 안 돌았을 때**: `run_log.txt`의 사유를 그대로 옮긴다.
"가중치 호스트 차단", "서버 미기동", "패키지 미설치", "토크나이저 불일치"처럼 구체적으로 쓴다.
다른 모델로 조용히 바꿔 끼우지 않는다.

**기록 형식** (`docs/failures.md`와 보고서 6장에 같은 형식으로):

```
실패 항목: (무엇이 실패했는가)
단계: (파이프라인의 어느 지점)
원문 오류: (run_log.txt 또는 터미널 출력 그대로)
원인: (왜 그렇게 됐는가 — 추정이면 추정이라고 밝힌다)
영향: (이 실패로 보고서에서 빠진 내용)
대안: (대신 무엇을 썼는가, 또는 대안 없음)
```

---

## 9. 파일 구성

```
skills/synthesis-route-report/
├── SKILL.md                      이 파일
├── references/
│   ├── models.md                 6개 모델의 설치·실행 명령과 검증 기록
│   ├── report_template.md        보고서 목차와 각 절에 쓸 내용
│   ├── writing_style.md          문체 규칙 — 글이 어색하면 이 파일을 고친다
│   ├── chemistry_notes.md        반응군별 화학 배경
│   └── literature_yields.json    문헌 수율과 그 출처
└── scripts/
    ├── run_pipeline.py           경로·조건·산출율 전체 실행
    ├── figures.py                근거 그림 6종
    ├── make_report.py            보고서 뼈대 생성
    ├── check_numbers.py          보고서 숫자 출처 점검
    ├── tree_figure.py            트리형 경로도
    ├── depict.py                 구조·반응식 이미지
    ├── test_templates.py         회귀 테스트
    ├── retro/                    역합성 (templates, stock, planner)
    ├── conditions/               조건 추천 (rules, 외부 모델 어댑터)
    ├── yields/                   산출율 (DRFP 학습·예측, 적용범위, Yield-BERT 어댑터)
    └── extras/                   MOPAC, EPI Suite 대체, 3D 접근성, 원자매핑
```

---

## 10. 내기 전 점검

- [ ] 산출율 숫자마다 출처가 붙어 있는가
- [ ] 성능 숫자마다 자료와 split이 붙어 있는가
- [ ] 적용범위 밖인 단계를 숫자로 적지 않았는가 ("예측하지 못함"으로 적었는가)
- [ ] 돌지 않은 모델을 "사용했다"고 쓰지 않았는가
- [ ] `docs/failures.md`에 실패가 원인까지 적혀 있는가
- [ ] 트리형 경로도가 3장에 들어가 있는가
- [ ] 그림마다 근거가 적힌 캡션이 있는가
- [ ] 물질 선정 이유가 한 문단 이상 있는가
- [ ] 가산점 내용이 8장에 모여 있는가
- [ ] `check_numbers.py`가 통과하는가
- [ ] 20쪽을 넘지 않는가
- [ ] 보고서 파일을 손으로 고치지 않았는가 (고쳤다면 `writing_style.md`로 되돌린다)
