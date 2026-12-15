# 하네스별 결과물 비교

같은 `SKILL.md`를 서로 다른 코딩 에이전트(하네스)에 물렸을 때 결과가 어떻게 달라지는지
기록한다. 보고서 8.4절의 근거 문서다.

이 문서에는 **실제로 실행한 것만** 적는다. 돌리지 않은 하네스는 "미실행"으로 남긴다.

---

## 1. 무엇이 하네스에 따라 달라지고, 무엇이 달라지지 않는가

이 스킬은 두 부분으로 나뉘어 있고, 둘의 성질이 다르다.

| 부분 | 무엇이 만드는가 | 하네스에 따라 달라지는가 |
|---|---|---|
| 숫자·표·그림·출처 표기 | `run_pipeline.py`, `figures.py`, `make_report.py` | **아니다.** 결정적 코드다 |
| 보고서 문장 | 하네스에 붙은 언어모델 | **그렇다.** 모델이 쓴다 |

이렇게 나눈 이유가 그대로 비교의 기준이 된다. 하네스를 바꿨을 때 숫자가 달라지면
그것은 스킬의 결함이고, 문장만 달라지면 설계대로 동작한 것이다.

---

## 2. 결정성 검증 — 같은 입력, 같은 출력

문장을 빼고 코드가 만드는 부분이 정말 하네스와 무관한지 먼저 확인했다.
같은 환경에서 같은 명령을 두 번 돌려 출력을 비교했다.

```bash
python3 skills/synthesis-route-report/scripts/run_pipeline.py \
  --smiles "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1" \
  --name "이마티닙" --out runs/imatinib --max-depth 7 --max-routes 3 --max-expansions 30000
# 같은 명령을 --out /tmp/run_rep2 로 한 번 더
```

| 비교 대상 | 결과 |
|---|---|
| `results.json` (실행시각·소요시간·출력경로 제외) | **완전 일치**, 33,521자 |
| `route_1/schemes/route_tree.png` | **바이트 단위 일치** |
| `route_1/structures/target.png` | **바이트 단위 일치** |
| 1회차 소요시간 | 85.0초 |
| 2회차 소요시간 | 87.9초 |

경로 탐색, 조건 추천, 수율 예측, 적용범위 판정, 그림 생성까지 전부 결정적이다.
난수를 쓰는 자리가 없고, 3D 좌표 생성도 고정 시드를 쓴다.
따라서 **하네스를 바꿔도 보고서의 숫자와 그림은 바뀌지 않는다.**

---

## 3. 하네스별 실행 기록

### 3.1 Claude Code (Opus 5) — 실행함

- 실행 일시: 2026-12-15
- 환경: Linux 컨테이너, Python 3.13 / 3.12 (rxn_yields용 별도 가상환경)
- 역할: 스킬 작성, 파이프라인 실행, 모델 학습·검증, 그림 생성

| 항목 | 결과 |
|---|---|
| 경로 탐색 | 2개 경로 (3단계 / 4단계), 6,408회 확장, solved=True |
| 실행한 모델 | DRFP, rxn_yields (Yield-BERT) |
| 실행 못 한 모델 | AiZynthFinder, SynthEx, ASKCOS, Parrot |
| 산출율 | 전 단계 "적용범위 밖" 판정 → 반응 클래스 전형값 사용 |
| 보고서 뼈대 | 28개 문장 자리 생성 |
| 전체 소요 | 파이프라인 85초 + 추가 분석 3종 + 그림 6종 |

이 하네스에서 모델 학습·검증까지 수행했다.

| 작업 | 소요 | 결과 |
|---|---|---|
| DRFP+XGBoost 학습 (3,955건) | 87초 | R² 0.9492, RMSE 6.216%, MAE 4.150% |
| Yield-BERT held-out 추론 (1,187건) | 69초 | R² 0.9483, RMSE 6.270, MAE 4.207 |
| 회귀 테스트 6항목 | 4분 50초 | 전부 통과 |

### 3.2 opencode + upstage/solar-pro4 — 이전 과제에서 실행함

같은 저장소의 `skills/synthex-solarpro4-pathway`가 이 조합으로 실행된 기록이다.
설정은 `C:\Users\DS\.config\opencode\opencode.json`, 모델은 `upstage/solar-pro4`.

그때의 스킬은 **Python이 설치되어 있지 않은 Windows 환경**을 전제로 했고,
그래서 계산을 하지 않고 Solar Pro 4의 웹 검색으로 경로를 정리하는 구조였다.
그 스킬의 SKILL.md는 SynthEx를 "실행하지 않았다"고 명시하고 있다.

| 항목 | 그때 (opencode + solar-pro4) | 지금 (이 스킬) |
|---|---|---|
| 경로의 출처 | 모델의 웹 검색과 사전 지식 | 템플릿 48종 기반 역합성 탐색 |
| 숫자의 출처 | 모델이 찾은 문헌값 | 파이프라인이 계산하고 출처를 붙인 값 |
| 재현성 | 검색 결과에 따라 달라짐 | 바이트 단위로 동일 |
| 적용범위 판정 | 없음 | 성분 구성 + 유사도 두 단계 |
| 구조 그림 | 없음 | 트리형 경로도 + 근거 그림 6종 |

이 대비가 이번 설계의 이유다. 모델에게 숫자를 맡기면 재현되지 않고 출처를 댈 수 없다.

### 3.3 opencode + upstage/solar-pro4 로 이 스킬 실행 — 미실행

이 스킬을 Solar Pro 4로 돌려 보고서 문장을 생성하는 경로는 아직 돌리지 않았다.
키가 환경변수에 들어 있어야 하고, 그 키는 이 작업 환경에 없다.

실행 방법은 아래 4절에 적었다. 실행하면 이 절을 채우고, 생성된 문장을 3.1의
문장과 비교해 차이를 적는다.

### 3.4 pi, feynman 등 다른 하네스 — 미실행

돌리지 않았다. 추측으로 채우지 않는다.

---

## 4. 재현 절차

다른 하네스에서 같은 비교를 하려면 아래를 그대로 따른다.

```bash
# 1) 결정적 부분 — 하네스와 무관하게 같아야 한다
export DRFP_MODEL_DIR=$PWD/models
export RXN_YIELDS_CHECKPOINT=<체크포인트 경로>      # 없으면 생략
R=runs/imatinib
python3 -W ignore skills/synthesis-route-report/scripts/run_pipeline.py \
  --smiles "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1" \
  --name "이마티닙" --out $R --max-depth 7 --max-routes 3 --max-expansions 30000
python3 -W ignore skills/synthesis-route-report/scripts/figures.py \
  --results $R/results.json --episuite $R/episuite/estimates.json \
  --models models --out $R/figures
python3 -W ignore skills/synthesis-route-report/scripts/make_report.py \
  --results $R/results.json --figures $R/figures/figures.json \
  --models models --out report/imatinib-보고서.md

# 2) 하네스가 달라지는 부분 — 문장 생성
export UPSTAGE_API_KEY=...        # 환경변수로만. 파일이나 대화에 쓰지 않는다
python3 skills/synthesis-route-report/scripts/solar_write.py \
  --in report/imatinib-보고서.md --out report/imatinib-보고서.md

# 3) 점검
python3 skills/synthesis-route-report/scripts/check_numbers.py \
  --report report/imatinib-보고서.md --results $R/results.json
```

opencode에서 돌릴 때는 1단계를 셸로 실행하고, 2단계 대신
`skills/synthesis-route-report/SKILL.md`를 읽히고 보고서를 쓰게 한다.
어느 쪽이든 1단계 산출물은 같아야 한다.

---

## 5. 비교할 때 볼 것

하네스를 바꿔 돌린 뒤 아래 네 가지를 본다. 앞의 둘은 같아야 하고, 뒤의 둘은 달라도 된다.

1. `results.json`이 (경로·시각 제외) 일치하는가 — **달라지면 스킬의 결함이다**
2. 보고서의 표와 숫자가 일치하는가 — **달라지면 스킬의 결함이다**
3. 문장의 길이와 어조 — 달라도 된다. 문체 규칙을 얼마나 지켰는지로 평가한다
4. 적용범위 밖 단계를 숫자로 바꿔 쓰지 않았는가 — **지키지 못하면 그 하네스의 실패다**

4번이 가장 중요한 비교 항목이다. 문체 규칙과 시스템 프롬프트가 "예측하지 못함"을
숫자로 바꾸지 말라고 지시하는데, 모델에 따라 이 지시를 어기고 숫자를 지어내는 경우가 있다.
그런 일이 일어나면 그 사실과 어느 단계에서였는지를 여기에 적는다.
