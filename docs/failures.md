# 실패 및 미실행 기록

파이프라인이 실행될 때마다 자동으로 추가된다. 사람이 지우지 않는다.

## 이마티닙 — 2026-12-15T15:23:27Z

대상 SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`

### AiZynthFinder — 미실행

- 역할: retrosynthetic route prediction
- 저장소: https://github.com/MolecularAI/aizynthfinder
- 원문 사유: package not installed (pip install aizynthfinder[all])
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.

### SynthEx — 미실행

- 역할: agentic route planning for complex targets
- 저장소: https://github.com/schwallergroup/synthex/tree/submission
- 원문 사유: package not installed (see references/models.md)
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.

### ASKCOSv2 context_recommender — 미실행

- 역할: reaction condition recommendation
- 저장소: https://gitlab.com/mlpds_mit/askcosv2/context_recommender
- 원문 사유: ASKCOS_CONTEXT_URL not set; start the context_recommender container
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.

### Parrot — 미실행

- 역할: reaction condition (catalyst/solvent/reagent/temperature) prediction
- 저장소: https://github.com/wangxr0526/Parrot
- 원문 사유: PARROT_DIR not set; clone wangxr0526/Parrot and download its checkpoints
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.


---

## 실행 시도 상세 기록 — 2026-12-15

위의 자동 기록은 파이프라인이 본 상태만 적는다. 아래는 그 상태에 이르기까지
실제로 무엇을 시도했고 어디서 막혔는지의 기록이다.

### AiZynthFinder — 설치 성공, 가중치 수령 실패

```
# 설치 (별도 가상환경, Python 3.12)
uv venv ~/work/aizenv --python 3.12
uv pip install "aizynthfinder[all]"      # 성공

# 가중치 내려받기
download_public_data ~/aizynth_data
```

- 원문 오류: `zenodo.org:443 — connect_rejected, HTTP 403 (this session's network settings don't allow this host)`
- 원인: AiZynthFinder의 정책망·템플릿·재고 파일은 Zenodo에만 올라가 있다.
  이 작업 컨테이너의 네트워크 설정이 `zenodo.org`를 허용하지 않는다.
  패키지 자체는 설치되었으므로 코드 문제가 아니라 호스트 차단이다.
- 같은 이유로 `huggingface.co`에서 대체 가중치를 받는 것도 막혔다.
- 영향: 역합성 경로를 AiZynthFinder로 내지 못했다. 대신 이 스킬의 내장 템플릿
  플래너(템플릿 48종)를 썼고, 보고서에 그 사실을 명시했다.
- 대안: 학교 PC의 `aizynth-env`에는 가중치가 이미 있다. 거기서
  `aizynthcli --config ~/aizynth_data/config.yml --smiles "<SMILES>"`로 실행하면
  같은 분자에 대한 비교가 가능하다. 아스피린에 대해서는 이미 검증되어 있다
  (`setup-backup/course-results/결과요약.md`: 탐색 3.05초, 36개 경로 성공).

### SynthEx — 설치·구동 성공, 실제 분자 실행 실패

```
git clone -b submission https://github.com/schwallergroup/synthex
cd synthex && uv sync --python 3.12 --frozen     # 성공
uv run python demo/run_demo.py                    # SynthEx offline demo: PASS
uv run synthex reaction validate ...              # valid reactionjson-1.0
uv run synthex route validate ...                 # valid routejson-1.0
uv run synthex validate-run runs/nature-demo      # valid run-manifest-1.0: complete, 5 checkpoint(s)
```

- 여기까지는 성공했다. 오프라인 데모(저장된 LLM 응답 5건 재생)와 스키마 검증이 통과했다.
- 실제 목표 분자로 돌리려면 LLM 호출이 필요한데, **코드에 Gemini 클라이언트만 있다.**
  `GEMINI_API_KEY`가 없으면 거기서 멈춘다.
- 원인: 모델 추상화 계층이 없어 Solar Pro 4로 바꿔 끼울 수 없다. 어댑터를 새로 써야 한다.
- 영향: 이마티닙에 대한 SynthEx 경로가 없다. "사용했으나 실제 분자에는 실패"가 정확한 표현이다.
- 대안: 없음. 키를 넣거나 어댑터를 쓰기 전까지는 돌지 않는다.
  키는 환경변수로만 넣고 저장소나 대화에 쓰지 않는다.

### ASKCOSv2 context_recommender — 코드 수령 성공, 가중치 수령 실패

```
git clone https://gitlab.com/mlpds_mit/askcosv2/context_recommender   # 성공 (596 KB)
```

- 원문 오류: `www.dropbox.com:443 — connect_rejected, HTTP 403`
- 원인: 모델 가중치가 Dropbox 링크로만 배포된다. 그 호스트가 허용 목록에 없다.
- 영향: 합성 조건을 ASKCOS로 내지 못했다. 내장 지식베이스(반응군 35종)를 썼고,
  보고서의 조건 표 출처가 `knowledge-base`로 적혀 있다.
- 대안: 학교 PC의 `context-env`에서 `uvicorn app.main:app --port 9901`로 띄운 뒤
  `ASKCOS_CONTEXT_URL=http://127.0.0.1:9901`을 주고 파이프라인을 다시 돌리면 된다.
  **반환 온도는 켈빈이므로 섭씨 변환이 필요하다.**

### Parrot — 코드 수령 성공, 가중치 수령 실패

```
git clone https://github.com/wangxr0526/Parrot    # 성공 (131 MB)
```

- 원문 오류: `drive.google.com:443 — connect_rejected, HTTP 403`
- 원인: 체크포인트가 Google Drive로만 배포된다. 그 호스트가 허용 목록에 없다.
- 영향: 온도·용매·시약 예측을 Parrot으로 내지 못했다.
- 대안: 학교 PC의 `parrot_cpu_env`에서 `inference.py`로 실행 가능하다.

### rxn_yields (Yield-BERT) — 성공, 단 토크나이저 불일치를 한 번 겪음

- 체크포인트는 저장소에 함께 배포되어 별도 내려받기가 필요 없었다.
- **첫 재현 시 R² 0.8613이 나왔다.** 공개값 0.9485와 어긋났다.
- 원인: 체크포인트의 어휘사전은 `>>`를 한 토큰으로 갖는데, 직접 쓴 SMILES 정규식이
  이것을 `>`와 `>`로 쪼갰다. 반응물과 생성물의 경계에서 `[UNK]` 두 개가 생겼다.
- 수정: 정규식을 `>>?`로 고쳤다. 재평가 결과 R² 0.9483, RMSE 6.270, MAE 4.207
  (FullCV_01 held-out 1,187건). 체크포인트 자체 기록값은 0.9485다.
- 교훈으로 남길 것: 성능 재현이 어긋나면 모델이 아니라 전처리를 먼저 의심한다.

### DRFP — 성공

- 가중치가 필요 없다. 지문을 직접 계산하고 XGBoost를 이 과제에서 학습했다.
- Dreher & Doyle HTE 자료 3,955건, FullCV_01 분할로 2,768건 학습 / 1,187건 평가.
- 학습 87초, R² 0.9492 / RMSE 6.216 % / MAE 4.150 %. 논문 참조값은 0.954다.
- 직렬화는 pickle(14 MB) → JSON(21 MB)을 거쳐 UBJ(14.4 MB)로 정했다.
  UBJ는 작고, 라이브러리 버전이 달라도 읽히며, 불러올 때 코드를 실행하지 않는다.

### MOPAC — 이 컨테이너에서는 미설치

- `pip install mopac`은 4.3 KB짜리 래퍼일 뿐 실행 파일이 없다.
- GitHub 릴리스에서 리눅스 바이너리를 받으려 했으나 자산 목록을 가져오지 못했다.
- 영향: 이마티닙 경로의 구조들에 대해서는 `.mop` 입력만 만들었다.
- 대안으로 쓴 것: 학교 PC에서 이미 실행한 MOPAC v23.2.5 PM6 계산 결과를
  방법 검증 패널로 썼다(`MOPAC_7_structures/pka_pm6/`). 보고서 8.2절에 들어 있다.

### 수율 모델 적용범위 게이트 — 버그를 발견해 고침

- 처음에는 적용범위 판정이 DRFP 모델에만 걸려 있었다. Yield-BERT는 게이트를 거치지
  않아, 학습한 적 없는 아마이드 결합 단계에 대해 44–52 %라는 숫자를 그대로 냈다.
- 원인: 두 모델이 같은 Buchwald–Hartwig 격자로 학습되었는데 게이트가 한쪽에만 적용되었다.
- 수정: `yields/predict.py`에 `_gate()`를 넣어 두 모델 모두 같은 판정을 거치게 했다.
  적용범위 밖이면 `value_percent`를 비우고 원래 숫자는 `raw_value_percent`에 남긴다.
  감사할 수 있도록 지우지는 않되, 아래 단계에서 인용할 수 없게 했다.
- 회귀 테스트 `test_applicability_gate_binds_every_yield_model`을 추가했다.

## 이마티닙 — 2026-12-16T09:46:33Z

대상 SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`

### SynthEx — 미실행

- 역할: agentic route planning for complex targets
- 저장소: https://github.com/schwallergroup/synthex/tree/submission
- 원문 사유: package not installed (see references/models.md)
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.

### ASKCOSv2 context_recommender — 미실행

- 역할: reaction condition recommendation
- 저장소: https://gitlab.com/mlpds_mit/askcosv2/context_recommender
- 원문 사유: ASKCOS_CONTEXT_URL not set; start the context_recommender container
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.


## 이마티닙 — 2026-12-16T09:47:52Z

대상 SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`

### SynthEx — 미실행

- 역할: agentic route planning for complex targets
- 저장소: https://github.com/schwallergroup/synthex/tree/submission
- 원문 사유: package not installed (see references/models.md)
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.


## 이마티닙 — 2026-12-16T09:51:44Z

대상 SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`

### SynthEx — 미실행

- 역할: agentic route planning for complex targets
- 저장소: https://github.com/schwallergroup/synthex/tree/submission
- 원문 사유: package not installed (see references/models.md)
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.


---

## 실행 시도 상세 기록 — 2026-12-16, 집 노트북 WSL (Ubuntu)

위 2026-12-15 기록의 실패 네 건 중 셋은 작업 컨테이너의 호스트 차단이 원인이었다.
집 노트북에서는 그 호스트들에 접근할 수 있어 다시 시도했고, 세 건이 풀렸다.
한 건은 여전히 실패다.

### AiZynthFinder — 해결, 실행 성공

- 환경: conda `aizynth-env`, WSL Ubuntu, CPU
- 설치: `aizynthfinder==4.4.1` 직접 설치. 기본 설치는 numpy 1.26.4와 충돌해서
  `pyarrow==18.1.0`, `dask==2026.8.0`으로 맞춰야 풀렸다.
- 가중치: Zenodo 대신 수업 자료 `aizynthfinder-course-assets.zip`을 Google Drive에서
  받아 `~/aizynth_data/data`에 풀고 `~/aizynth_data/config.yml`에 절대경로로 적었다.
- 명령: `aizynthcli --config ~/aizynth_data/config.yml --smiles "<이마티닙 SMILES>"`
- 결과: 경로 102종 중 86종 해결, 상위 경로 2단계, 전구체 3종 전부 ZINC 재고에 있음,
  state score 0.994. 원본 출력은 `imatinib/raw/aizynth_imatinib.json.gz`.
- 함정: 출력 파일 이름이 `.json.gz`인데 실제로는 압축되지 않은 JSON이다.
  `gzip.open`으로 열면 `BadGzipFile`이 난다. 앞 2바이트를 보고 여는 쪽을 고르면 된다.

### ASKCOS context_recommender — 해결, 실행 성공

- 환경: conda `context-env`, `uvicorn app.main:app --port 9901`
- 가중치: `scripts/download_trained_models.sh`
- 호출: `POST /api/v2/condition/FP`, 단계별 상위 3건 저장
- 함정: 온도 단위가 켈빈이다. 성분 양(`amt`)에는 단위가 없다. 시간과 분위기는 내지 않는다.
- 원본 출력: `imatinib/raw/askcos_raw.json`

### Parrot — 해결, 실행 성공

- 환경: conda `parrot_cpu_env`
- 가중치: `preprocess_script/download_data.py` (gdown)
- 명령: `python inference.py --config_path configs/config_inference_use_uspto.yaml
  --input_path <in.txt> --output_path <out.csv> --num_workers 2
  --inference_batch_size 8 --gpu -1`
- 함정: 온도를 내지 않는다. 염기 전용 열이 없어 염기 역할 시약도 `reagent1`에 들어온다.
- 원본 출력: `imatinib/raw/parrot_raw.csv`

### rxn_yields (Yield-BERT) — 실행 성공, 두 단계 모두 적용범위 밖

- 체크포인트: `buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10`
- 라벨 복원: 학습 split 2767행 기준 평균 32.7096, 표준편차 27.1625
- 결과: 이마티닙 경로의 두 단계 모두 `applicable_as_yield_prediction: false`.
  모델이 그래도 내놓은 숫자는 48.72와 40.62지만 **이 값은 수율이 아니다.**
  보고서에는 수율로 쓰지 않고 원시 출력으로만 기록했다.
- 원본 출력: `imatinib/raw/yieldbert_route_results.json`

### SynthEx — 여전히 실패

- 설치와 오프라인 재생 데모(`uv sync --python 3.11 --frozen`)는 통과했다.
  단, 저장된 가짜 응답을 재생한 것이지 실제 LLM 실행이 아니다.
- 코드에 Gemini 클라이언트만 있고 Upstage Solar용 어댑터가 없다.
  Gemini 키 없이 실제 분자를 돌릴 방법이 없다.
- 그래서 여섯 모델 중 이 하나만 '미수행'으로 남았다. 보고서에 '사용함'으로 적지 않는다.

### 알아낸 것 — Yield-BERT는 입력 SMILES 성분 순서에 민감하다

적용범위 **안**의 Buchwald-Hartwig 반응 1건(실제 수율 73.14 %)을 네 가지 표기로 넣어
확인했다. 성분 순서만 바꾸면 83.52 → 77.18, 83.19 → 76.65으로 6.3~6.5 %p 움직이고,
Pd 전촉매의 원자 대괄호를 정규화하면 0.3~0.5 %p만 움직인다. 토크나이저 문제가 아님을
따로 확인했다(두 문자열 모두 203 토큰, `>>`는 한 토큰, `[UNK]` 0개).
처음에는 대괄호 쪽을 원인으로 짚었는데 틀렸다. 원인은 성분 순서다.
그래서 입력은 원 논문 `generate_buchwald_hartwig_rxns`가 만드는 순서를 유지한다.
수치는 `skills/synthesis-route-report/references/input_sensitivity.json`에 있다.

## 이마티닙 — 2026-12-16T13:22:46Z

대상 SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`

### SynthEx — 미실행

- 역할: agentic route planning for complex targets
- 저장소: https://github.com/schwallergroup/synthex/tree/submission
- 원문 사유: package not installed (see references/models.md)
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.


## 이마티닙 — 2026-12-16T13:51:02Z

대상 SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`

### SynthEx — 미실행

- 역할: agentic route planning for complex targets
- 저장소: https://github.com/schwallergroup/synthex/tree/submission
- 원문 사유: package not installed (see references/models.md)
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.


## 이마티닙 — 2026-12-16T14:31:07Z

대상 SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`

### SynthEx — 미실행

- 역할: 복잡한 표적에 대한 에이전트형 경로 탐색
- 저장소: https://github.com/schwallergroup/synthex/tree/submission
- 원문 사유: 설치됨(uv sync --python 3.11 --frozen), 오프라인 데모 PASS(저장된 응답 재생이며 실제 LLM 실행이 아님), 실제 목표 분자 실행은 미수행 — 코드에 Gemini 클라이언트만 있고 Solar 어댑터와 Gemini 키가 없음
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.


## 이마티닙 — 2026-12-16T18:28:48Z

대상 SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`

### SynthEx — 미실행

- 역할: 복잡한 표적에 대한 에이전트형 경로 탐색
- 저장소: https://github.com/schwallergroup/synthex/tree/submission
- 원문 사유: 설치됨(uv sync --python 3.11 --frozen), 오프라인 데모 PASS(저장된 응답 재생이며 실제 LLM 실행이 아님), 실제 목표 분자 실행은 미수행 — 코드에 Gemini 클라이언트만 있고 Solar 어댑터와 Gemini 키가 없음
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.


## 이마티닙 — 2026-12-17T01:12:27Z

대상 SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`

### SynthEx — 미실행

- 역할: 복잡한 표적에 대한 에이전트형 경로 탐색
- 저장소: https://github.com/schwallergroup/synthex/tree/submission
- 원문 사유: 설치됨(uv sync --python 3.11 --frozen), 오프라인 데모 PASS(저장된 응답 재생이며 실제 LLM 실행이 아님), 실제 목표 분자 실행은 미수행 — 코드에 Gemini 클라이언트만 있고 Solar 어댑터와 Gemini 키가 없음
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.


## 2026-12-18 — 작성 모델이 자리 밖의 생성 줄을 고쳤다 (Solar 4차)

- 증상: 보고서 5.2·5.3절의 생성 문장 "…적용범위 밖이라 모델 수율이 **없다**"가
  "…**있다**"로 바뀌어 있었다. 파이프라인이 계산한 것과 정반대다.
  함께 `DRFP이다 → DRFP임`, `했다 → 했음`, 표 칸의 `페놀 O–H → phenol O–H`도
  바뀌어 있었다. 모두 `> **[WRITE n]**` 자리 **밖**의 줄이다.
- 왜 못 잡았나: 숫자가 하나도 바뀌지 않아 `check_numbers.py`는 통과했다.
  자리 표시도 전부 지워져 있었다. 어조를 자기 문장에 맞추다가 생긴 것으로 보인다.
- 조치: `scripts/check_generated.py`를 만들어 뼈대와 보고서를 한 줄씩 대조한다.
  자리 밖 줄이 하나라도 달라지면 실패로 잡고, `--fix`로 뼈대의 줄을 되돌린다.
  제출본의 다섯 줄은 그 방식으로 되돌렸다(보고서를 손으로 고치지 않았다).
  규칙은 `references/writing_style.md` 0-0절과 `SKILL.md` 5절에 넣었다.
- 교훈: 숫자 검사만으로는 부족하다. **생성한 줄이 그대로 살아 있는지**도 검사해야
  한다. 작성 모델이 고칠 수 있는 것은 자기 자리뿐이다.

## 2026-12-18 — 작성 모델이 사실을 뒤집고 근거를 빠뜨렸다 (Solar 4차, PDF 검토)

공주님이 PDF를 읽고 찾은 것들이다. 세 가지가 서로 다른 종류의 실패였다.

- **뜻이 뒤집힘**: 3.N절과 7장이 "적용범위 **안**이라 모델 수율을 비교할 수 없다"고
  썼다. 사실은 적용범위 밖이라 모델 수율이 아예 없는 것이고, 원인과 결과가 뒤집혔다.
  8.5절은 "1차가 한 줄 자리 표시 형식으로 성공"이라고 썼는데 1차는 옛 형식이었고
  한 줄 형식은 3차부터다. 바로 위 표와 어긋난다.
- **지시문 누출**: 8.5절이 "표의 숫자를 다시 적지 않으며, 두 문단 이내로 적음."으로
  끝났다. 힌트의 말을 명사형으로 바꿔 본문에 옮긴 것이라 기존 검사가 못 잡았다.
- **화학 오류**: 1절이 피리딘 질소가 피리미딘 C2를 활성화한다고 썼다(활성화는
  피리미딘 자신의 고리 질소 둘이 한다). 4-메틸벤젠-1,3-다이아민을 '아닐린',
  아마이드 중간체를 'N-페닐벤즈아마이드'로 불렀다. 둘 다 틀린 이름이다.
- **근거 누락**: 다이아민의 아실화 선택성 설명, 파클리탁셀 탐색 실패 사례,
  8.3절 아닐린 대조군, 6.2절의 호스트 차단·numpy 충돌·BadGzipFile·게이트 버그가
  빠졌다. 2절과 6.2절에는 SynthEx 문단이 중복됐다.

조치는 전부 스킬 쪽이다.

- `references/species_names.json`을 만들어 화학종 이름을 코드가 찍는다. 이름이 없는
  화학종은 SMILES를 쓴다. 이름을 지어낼 여지를 없앴다.
- 구조에 대한 주장은 `references/target_facts.json`의 `structure_notes`에서 읽어
  1절에 싣고, 힌트가 그 범위를 벗어나지 말라고 못 박는다.
- 반드시 들어가야 하는 근거는 힌트에 이름으로 적었다(파클리탁셀, 8.3 대조군,
  6.2의 네 가지 실패, 다이아민 선택성). SynthEx는 6.2절에서만 쓴다.
- 분량과 "표의 숫자를 다시 적지 않는다"는 힌트에서 빼고 `writing_style.md`
  0-2절로 옮겼다. 힌트에 있으면 본문으로 새어 나온다.
- `check_numbers.py`가 작성 지시 문구를 본문 어디에서나 잡는다(명사형 포함).
- `scripts/check_claims.py`를 만들어 결과와 반대로 쓴 문장을 잡는다. 4차 원본에서
  네 곳을 잡아냈고 정상 문장은 하나도 걸리지 않았다.

## 2026-12-18 — 금지형 힌트가 본문으로 샌다 (Solar 5차)

4차의 아홉 건은 모두 고쳐졌으나 같은 종류의 누출이 다시 났다. 이번에는 세 곳이다.

- 8.5절 끝: "어느 회차가 어느 형식이었는지는 표의 날짜 순서대로만 읽고, 1차가
  한 줄 형식이었다고 쓰지 않음." (공주님이 찾음)
- 8.1절 끝: "표에 없는 값을 새로 쓰지 않음."
- 8.2절: "…수치를 지어내지 않음."

세 곳 모두 **힌트의 금지 문구를 명사형 문장으로 바꾼 것**이다. 원인은 힌트가
"~하지 말 것"을 담고 있었다는 데 있다. 작성 모델에게 금지를 보여주면 그 금지를
보고서 문장으로 옮긴다.

조치

- 힌트에서 금지형을 전부 걷어내고 긍정문으로 바꿨다. "수율을 근거로 들지 말 것"은
  "근거는 단계 수와 출발물질 접근성과 탐색 근거이고, 수율이 빠지는 까닭은
  「모든 단계가 적용범위 밖이라 모델 수율이 없다」이다"가 된다.
- 일반적인 금지는 `references/writing_style.md` 0-3절에 모았다. 작성 모델은
  그 파일을 읽지만 본문으로 옮기지 않는다. 뼈대에 적혀 있으면 옮긴다.
- `make_report.py`의 `slot()`이 금지형이 든 힌트를 거부한다. 뼈대 생성이 실패하므로
  금지형 힌트가 다시 들어올 수 없다.
- `check_numbers.py --scaffold`: 생성된 줄을 제외하고 본문만 검사한다. 파이프라인이
  찍는 문장에도 "적지 않는다"가 있어서 구분이 필요했다. 명사형 누출 문구도
  목록에 넣었다. 5차 원본에서 세 곳을 모두 잡았다.

## 2026-12-21 — 작성 모델이 뼈대 자체를 고쳤다 (Solar 7차)

- 증상: 공주님이 제출본을 받아 보니 `report/imatinib-보고서.scaffold.md`가 바뀌어 있었다.
  8.2절 MOPAC 표의 벤조카인 행이 옛 문구("탐색적 추정 — 보고서 본문에 쓰지 않음")로
  되돌아가 있었다. 저장소의 뼈대는 그 셀을 "탐색적 추정 — 신뢰할 수 없음"으로 고친
  뒤였다(커밋 fccd270). 작성 모델이 자기 보고서와 뼈대를 "통일"한 것으로 보인다.
- 왜 못 잡았나: `check_generated.py`는 보고서를 **뼈대와** 대조한다. 뼈대가 함께
  바뀌면 둘이 서로 맞으므로 통과한다. 숫자도 바뀌지 않아 `check_numbers.py`도 통과한다.
  **대조의 기준이 되는 파일을 고치면 대조가 아무것도 확인하지 못한다.**
- 공주님 조치: 저장소의 뼈대를 기준으로 `check_generated.py --fix`를 돌려 보고서의
  그 줄을 되돌렸다. 제출본은 세 검사를 모두 통과하고 20쪽이다.
- 조치: `make_report.py`가 뼈대를 만들 때 `<뼈대>.sha256`에 지문을 함께 쓴다.
  `check_generated.py`는 보고서를 보기 전에 뼈대가 그 지문과 같은지부터 확인하고,
  다르면 대조를 하지 않고 실패로 끝낸다. 지문 파일이 없으면 그 사실을 알린다.
  저장소의 현재 뼈대를 다시 만들어 바이트 단위로 같음을 확인한 뒤 지문을 넣었다.
- 교훈: 검사는 기준이 되는 파일이 그대로일 때만 검사다. 작성 모델이 쓸 수 있는 범위는
  보고서의 자기 자리뿐이고, 뼈대·근거 파일·스킬은 읽기만 한다.
- 8.5절 표에는 이 회차가 실리지 않는다. 그 표는 이 보고서의 문장을 쓴 실행
  **직전까지**의 기록이기 때문이다(표는 자기 자신을 기록할 수 없다). 그래서 이 사례는
  이 파일에 남긴다.

## 이마티닙 — 2026-12-19T19:40:35Z

대상 SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`

### SynthEx — 미실행

- 역할: 복잡한 표적에 대한 에이전트형 경로 탐색
- 저장소: https://github.com/schwallergroup/synthex/tree/submission
- 원문 사유: 설치됨(uv sync --python 3.11 --frozen), 오프라인 데모 PASS(저장된 응답 재생이며 실제 LLM 실행이 아님), 실제 목표 분자 실행은 미수행 — 코드에 Gemini 클라이언트만 있고 Solar 어댑터와 Gemini 키가 없음
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.


## 이마티닙 — 2026-12-19T19:46:37Z

대상 SMILES: `Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1`

### SynthEx — 미실행

- 역할: 복잡한 표적에 대한 에이전트형 경로 탐색
- 저장소: https://github.com/schwallergroup/synthex/tree/submission
- 원문 사유: 설치됨(uv sync --python 3.11 --frozen), 오프라인 데모 PASS(저장된 응답 재생이며 실제 LLM 실행이 아님), 실제 목표 분자 실행은 미수행 — 코드에 Gemini 클라이언트만 있고 Solar 어댑터와 Gemini 키가 없음
- 영향: 이 모델의 결과가 보고서에 없다. 보고서에 '사용함'으로 적지 않는다.

