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
