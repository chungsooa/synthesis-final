# 사용 모델 정보

이 스킬이 쓰는 6개 공개 모델의 출처, 설치 방법, 실행 명령이다.
"검증됨"으로 표시된 명령은 이 과목의 실습 환경(Ubuntu + miniforge)에서 실제로 실행되어
결과를 낸 명령이다. 출처는 저장소의 `setup-backup/history_full.txt`와 `setup-backup/test_all.sh`.

| 기록 | 위치 |
|---|---|
| 실습 환경의 conda 환경 목록 | `setup-backup/conda_envs.txt` |
| 5개 모델 일괄 점검 스크립트 | `setup-backup/test_all.sh` |
| 전체 셸 히스토리 | `setup-backup/history_full.txt` |
| AiZynthFinder 아스피린 실행 결과 | `setup-backup/course-results/` |
| 각 환경의 패키지 고정 목록 | `setup-backup/env_*.yml`, `setup-backup/explicit_*.txt` |

---

## 1. AiZynthFinder — 합성 경로 예측

- GitHub: https://github.com/MolecularAI/aizynthfinder
- 논문: Genheden et al., *J. Cheminform.* 2020, 12, 70;
  4.0판은 Saigiridharan et al., *J. Cheminform.* 2024, 16, 57
- 라이선스: MIT
- 방식: 템플릿 기반 단일단계 확장 정책(신경망)에 몬테카를로 트리 탐색(MCTS)을 결합.
  USPTO 특허 반응에서 추출한 템플릿과 ZINC 재고 목록을 쓴다.

### 설치

```bash
conda create "python>=3.10,<3.13" -n aizynth-env
conda activate aizynth-env
python -m pip install "aizynthfinder[all]"
download_public_data ~/aizynth_data     # 모델·템플릿·재고 파일 + config.yml 생성
```

`download_public_data`는 zenodo.org에서 약 1 GB를 내려받는다.
**방화벽이 zenodo.org를 막으면 여기서 실패한다.** 이 경우 내장 템플릿 플래너로 대체하고
보고서에 "AiZynthFinder 가중치 미확보"로 기록한다.

### 실행 (검증됨)

```bash
conda activate aizynth-env
aizynthcli --config ~/aizynth_data/config.yml --smiles "CC(=O)Oc1ccccc1C(=O)O"
```

경로를 파일로 받으려면:

```bash
aizynthcli --config ~/aizynth_data/config.yml --smiles target.smi \
  --policy uspto --filter uspto --stocks zinc --output aspirin_routes.json
```

### 검증된 결과 (아스피린, 2026-11-11)

- 버전 4.4.1, 탐색 3.05초
- `is_solved: True`, 해결된 경로 36개 / 생성 후보 46개
- 선택된 1단계 경로: 아세트산 무수물 + 살리실산 → 아스피린 (둘 다 재고에 있음),
  템플릿 확률 p = 0.726
- 주의: `is_solved`는 설정한 ZINC 목록 기준으로 탐색이 끝났다는 뜻이고,
  수율이나 조건이 검증되었다는 뜻이 아니다.

### 이 스킬에서의 연결

`scripts/retro/aizynth_adapter.py`가 환경변수 `AIZYNTH_CONFIG`에 config.yml 경로가 있으면
AiZynthFinder를 호출한다. 없으면 `scripts/retro/planner.py`의 내장 플래너를 쓴다.

```bash
export AIZYNTH_CONFIG=~/aizynth_data/config.yml
```

---

## 2. SynthEx — 복잡 천연물 경로 계획

- GitHub: https://github.com/schwallergroup/synthex/tree/submission
- 논문: Armstrong, Nguyen et al., "Strategy-first synthesis planning for complex natural
  products", arXiv:2608.07454 (2026)
- 라이선스: MIT
- 방식: 언어모델이 절단을 원자 수준 그래프 편집(ReactionJSON)으로 직접 쓴다.
  StrategyGenerator → RouteBuilder → Critic → Improvement → Analysis의 5개 에이전트가 순차 실행.
  저자 보고로는 1,098개 천연물 벤치마크에서 템플릿 엔진과 결합 시 67.2% 해결
  (템플릿 단독 13.8%). 저자 자신의 프리프린트 수치이며 독립 검증되지 않았다.

### 설치

```bash
git clone -b submission https://github.com/schwallergroup/synthex
cd synthex
uv sync --python 3.11 --frozen
uv run python demo/run_demo.py        # "SynthEx offline demo: PASS"가 나와야 한다
```

전체 환경은 `uv sync --python 3.11 --frozen --extra manuscript`, 약 2 GB. GPU는 필요 없다.

### 제약

- 실제 워크플로는 Gemini 자격증명이 필요하다 (`GEMINI_API_KEY`).
- AiZynthFinder와 결합하려면 재고·정책 파일을 따로 준비해야 한다.
- 벤치마크 데이터와 결과 번들은 저장소에 포함되어 있지 않다.

### 이 스킬에서의 연결

`GEMINI_API_KEY`와 `synthex` 패키지가 모두 있을 때만 호출된다.
둘 중 하나라도 없으면 `run_log.txt`에 사유가 남고 내장 플래너로 간다.
**API 키 값은 어떤 출력물에도 쓰지 않는다. 환경변수 이름의 존재 여부만 확인한다.**

---

## 3. ASKCOSv2 context_recommender — 합성 조건 추천

- GitLab: https://gitlab.com/mlpds_mit/askcosv2/context_recommender
- 라이선스: MIT (모델도 동일)
- 방식: 반응 SMILES를 받아 촉매·용매·시약·온도 후보를 순위와 함께 돌려준다.
  v1은 신경망 분류기, v2는 그래프(GRAPH)와 지문(FP) 두 가지 백본.

### 설치 및 기동

```bash
export ASKCOS_REGISTRY=registry.gitlab.com/mlpds_mit/askcosv2/askcos2_core
docker build -f Dockerfile -t ${ASKCOS_REGISTRY}/context_recommender:1.0-cpu .
sh scripts/download_trained_models.sh
sh scripts/serve_cpu_in_docker.sh
```

Docker 없이 직접 띄우는 방법 (실습 환경에서 쓴 방법, 검증됨):

```bash
conda activate context-env
cd ~/context_recommender
pip install fastapi==0.95.1 pillow==10.1.0 protobuf==3.19.0 pydantic==1.10.12 \
  rdchiral==1.1.0 requests==2.31.0 scikit-learn==1.0.2 scipy==1.7.3 \
  tensorflow-cpu==2.7.4 urllib3==1.26.16 uvicorn==0.21.1 zipp==3.20.2
sh scripts/download_trained_models.sh
nohup uvicorn app.main:app --host 0.0.0.0 --port 9901 > server.log 2>&1 &
sleep 40
curl -X GET 0.0.0.0:9901/health      # {"message":"Alive!"}
```

### 질의 (검증됨)

```bash
curl http://0.0.0.0:9901/api/v2/condition/FP \
  --header "Content-Type: application/json" \
  --request POST \
  --data '{"smiles": "CC(=O)O.Fc1ccccc1Nc1cccc2ccccc12>>Cc1c2cccc(F)c2nc2c1ccc1ccccc12",
           "reagents": ["CC(=O)O"], "n_conditions": 3}'
```

v2 응답 형식:

```
List[{"agents": List[{"smi_or_name": str, "role": str}],
      "temperature": float,
      "score": float}]
```

v1은 `/api/v1/condition_cleaned` 또는 `/api/v1/condition_uncleaned`를 쓴다.
`condition_cleaned`는 `[온도, 용매, 시약, 촉매]` 배열을 돌려준다.

### 이 스킬에서의 연결

```bash
export ASKCOS_CONTEXT_URL=http://0.0.0.0:9901
```

`scripts/conditions/askcos_adapter.py`가 `/health`를 먼저 확인하고, 살아 있으면
각 단계의 반응 SMILES를 보낸다. 응답은 내장 지식베이스 추천과 **나란히** 보고서에 실린다.
둘이 다르면 다르다고 쓴다. 한쪽으로 몰아서 쓰지 않는다.

---

## 4. Parrot — 합성 조건 예측

- GitHub: https://github.com/wangxr0526/Parrot
- 논문: Wang, Hou, Yao et al., *Research* 2023, 6, 0231. DOI 10.34133/research.0231
- 라이선스: MIT
- 방식: 사전학습된 트랜스포머가 반응 SMILES에서 촉매·용매·시약·온도를 함께 예측한다.
  USPTO-Condition으로 학습한 모델과 Reaxys-TotalSyn-Condition으로 학습한 모델이 따로 있고,
  **온도 예측은 Reaxys 설정이 더 적합하다**고 저자가 밝히고 있다.

### 설치

```bash
git clone https://github.com/wangxr0526/Parrot
cd Parrot
conda env create -f envs.yaml -n parrot_cpu_env
conda activate parrot_cpu_env
pip install gdown wtforms flask flask_bootstrap
python preprocess_script/download_data.py     # Google Drive에서 데이터·체크포인트
unzip -oq dataset/pretrain_data.zip -d dataset
unzip -oq outputs/Parrot_train_in_USPTO_Condition_enhance.zip -d outputs
unzip -oq outputs/best_rcm_model_pretrain.zip -d outputs
unzip -oq outputs/best_mlm_model_pretrain.zip -d outputs
```

필요 버전: Python 3.7+, PyTorch 1.10+, RDKit 2019+, Transformers 4.18.0,
Simpletransformers 0.63.6. Linux에서 테스트되었다.

### 실행 (검증됨, CPU)

```bash
conda activate parrot_cpu_env
cd ~/Parrot
python inference.py \
  --config_path configs/config_inference_use_uspto.yaml \
  --input_path test_files/input_demo.txt \
  --output_path test_files/predicted_conditions.csv \
  --num_workers 2 --inference_batch_size 8 --gpu -1
```

`--gpu -1`이 CPU 실행이다. 온도 예측이 목적이면
`configs/config_inference_use_reaxys.yaml`을 쓴다.
입력은 한 줄에 반응 SMILES 하나인 텍스트 파일이다.

웹 UI는 `cd web_app && python app.py` 후 http://127.0.0.1:8000.

### 이 스킬에서의 연결

```bash
export PARROT_DIR=~/Parrot
```

`scripts/conditions/parrot_adapter.py`가 경로의 단계들을 임시 입력 파일로 모아
한 번에 추론하고 CSV를 파싱한다.

---

## 5. rxn_yields — 반응 수율 예측 (BERT)

- GitHub: https://github.com/rxn4chemistry/rxn_yields
- 논문: Schwaller et al., "Prediction of chemical reaction yields using deep learning",
  *Mach. Learn.: Sci. Technol.* 2021, 2, 015016.
  데이터 증강: Schwaller et al., ChemRxiv 2020.
- 라이선스: MIT
- 방식: rxnfp 반응 지문 모델(BERT 계열 인코더)에 회귀 헤드를 붙여 미세조정.
  분자 순서 치환과 SMILES 무작위화로 증강하고, 테스트 시 증강으로 불확실도를 추정한다.

### 설치

```bash
conda create -n yields python=3.6
conda activate yields
conda install -c rdkit rdkit=2020.03.3.0
conda install -c tmap tmap
git clone https://github.com/rxn4chemistry/rxn_yields
cd rxn_yields && pip install -e .
```

미세조정된 모델은 rxnfp 사전학습 모델과 같은 폴더 구조로 로드해야 한다.
`trained_models/buchwald_hartwig/{name}_split_{split}/` 형태다.

### 데이터

- **Buchwald-Hartwig**: Ahneman et al.의 C–N 교차결합 HTE 세트
  (`data/Buchwald-Hartwig/Dreher_and_Doyle_input_data.xlsx`, 3,955 반응)
- **Suzuki-Miyaura**: Perera et al.의 HTE 세트
  (`data/Suzuki-Miyaura/aap9112_Data_File_S1.xlsx`).
  Buchwald-Hartwig에서 튜닝한 초매개변수가 그대로 전이되었다고 보고되어 있다.
- **USPTO**: Lowe의 특허 반응. 저자들이 "수율이 잡음이 많아 수율 예측에 부적합"하다고 밝혔다.

반응 SMILES는 `rxn_yields/data.py`의 `generate_buchwald_hartwig_rxns`로 만든다.
정방향 템플릿과 고정 파트너(p-톨루이딘, Pd 촉매)가 그 함수 안에 하드코딩되어 있다.

### 실행 (검증됨)

실습 환경에서는 `predict_demo.py`를 직접 작성해 `trained_models/buchwald_hartwig/`의
체크포인트를 불러 예측값과 실제값을 비교했다 (`setup-backup/history_full.txt` 86–112행).

### 이 스킬에서의 연결

```bash
export RXN_YIELDS_CHECKPOINT=~/rxn_yields/trained_models/buchwald_hartwig/FullCV_01_split_2768
```

`scripts/yields/rxn_yields_adapter.py`가 체크포인트가 있을 때만 호출한다.
Python 3.6 환경이 필요하므로 보통은 6절의 DRFP 모델이 대신 쓰인다.

---

## 6. DRFP — 차등 반응 지문 + 수율 모델

- GitHub: https://github.com/reymond-group/drfp
- 논문: Probst, Schwaller & Reymond, "Reaction Classification and Yield Prediction using the
  Differential Reaction Fingerprint DRFP", *Digital Discovery* 2022, 1, 91
- 라이선스: MIT
- 방식: 반응 SMILES의 화살표 좌우에서 원형 분자 n-gram 집합을 만들고 그 **대칭차집합**을
  이진 지문으로 접는다. 학습이 필요 없고, 반응물과 시약을 구분할 필요도 없다.

### 설치 (가볍다, 가중치 다운로드 없음)

```bash
pip install drfp
```

### 사용 (검증됨)

```python
from drfp import DrfpEncoder
fps = DrfpEncoder.encode(["CC(=O)OC(C)=O.O=C(O)c1ccccc1O>>CC(=O)Oc1ccccc1C(=O)O"])
print(len(fps[0]), int(fps[0].sum()))     # 2048 비트, 켜진 비트 수
```

`encode`의 주요 인자: `n_folded_length`(기본 2048), `radius`(기본 3).

### 이 저장소에서 학습한 모델

`scripts/yields/train_drfp_model.py`가 DRFP 논문의 수율 예측 프로토콜을 그대로 재현한다.

```bash
python3 -I -W ignore skills/synthesis-route-report/scripts/yields/train_drfp_model.py \
  <Dreher_and_Doyle_input_data.xlsx 경로> models FullCV_01
```

- 데이터: Buchwald-Hartwig HTE 3,955 반응
- 분할: 논문의 `FullCV_01` 순서대로 앞 70% 학습 / 뒤 30% 테스트
- 지문: DRFP 2048비트, radius 3
- 모델: XGBoost (n_estimators 999, max_depth 12, lr 0.0129)

**학습 결과 (이 저장소의 `models/drfp_bh_metrics.json`)**

| 지표 | 값 |
|---|---|
| 테스트 R² | 0.9492 |
| 테스트 RMSE | 6.22 % |
| 테스트 MAE | 4.15 % |
| 논문 보고값 (R², FullCV 평균) | 0.954 |

논문 값과 0.005 차이로, 재현에 성공했다고 볼 수 있다.

### 적용범위 제한 (중요)

이 모델은 **한 종류의 아닐린(p-톨루이딘)과 한 계열의 아릴 할라이드로 이루어진
C–N 커플링 평판 실험**으로만 학습되었다. 아마이드 커플링이나 고리화 반응에
적용하면 자신 있게 틀린 숫자를 낸다.

그래서 `scripts/yields/predict.py`는 질의 반응의 DRFP 지문과 학습 세트 사이의
최대 Tanimoto 유사도를 계산하고, **0.40 미만이면 예측값을 아예 내지 않는다.**
이때는 반응 클래스 사전값으로 넘어가고 그 사실이 보고서에 남는다.

실제 보류 데이터에서의 동작 확인:

| 실제 수율 | 예측 | 최대 Tanimoto | 적용범위 |
|---|---|---|---|
| 70.9 % | 61.8 % | 0.89 | 내 |
| 0.0 % | 0.0 % | 0.96 | 내 |
| 2.0 % | 3.6 % | 0.89 | 내 |
| (아마이드 커플링) | 미출력 | 0.05 | 밖 |

---

## 7. 내장 엔진 (외부 모델이 없을 때)

외부 모델이 하나도 없어도 스킬은 동작한다. 그 경우 쓰이는 것들이다.

| 엔진 | 파일 | 근거 |
|---|---|---|
| 템플릿 역합성 플래너 | `scripts/retro/planner.py` | 손으로 선별한 명명 반응 48종 템플릿 + 최우선 탐색 |
| 재고 모형 | `scripts/retro/stock.py` | 흔한 빌딩블록 명시 목록 + 복잡도 휴리스틱 |
| 조건 지식베이스 | `scripts/conditions/rules.py` | 반응 클래스 35종, 각 2–3개 조건 세트와 문헌 근거 |
| 수율 사전값 | `scripts/yields/predict.py` | 클래스별 문헌 전형 수율 + 작용기 감점 |

내장 플래너의 검증 (`scripts/test_templates.py`):

- 이마티닙 → N-알킬화 + 아마이드 커플링 + 클로로피리미딘 SNAr (Novartis 공정 경로와 일치)
- 셀레콕시브 → Knorr 피라졸 고리화 (문헌 경로와 일치)
- 오시머티닙 → 인돌 C3 결합 + SNAr + 3급 아민 SNAr + 아크릴아마이드 형성
- 파클리탁셀 → **경로 없음.** 템플릿 라이브러리에 탁산 골격 구축 반응이 없다.
  이것이 올바른 동작이며, 억지 경로를 내지 않는 것이 설계 의도다.

내장 엔진의 한계는 보고서에 반드시 적는다.

- 템플릿에 없는 절단은 영원히 제안되지 않는다
- 재고 휴리스틱은 낙관적이다. 실제 카탈로그 확인이 필요하다
- 위치선택성·입체선택성·보호기 전략을 검사하지 않는다
