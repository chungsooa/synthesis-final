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

같은 저장소의 `skill-practice/synthex-solarpro4-pathway`가 이 조합으로 실행된 기록이다.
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

### 3.3 opencode + upstage/solar-pro4 로 이 스킬 실행 — 실행함

보고서 문장을 Solar Pro 4로 생성하는 경로다. 공주님의 노트북에서 돌렸다.
키는 환경변수로만 주었고 저장소에는 들어 있지 않다.

| 회차 | 실행 일시 | 환경 | 소요 | 도구 호출 | 외부 모델 재실행 | check_numbers |
|---|---|---|---|---|---|---|
| 1차 | 2026-12-16 | 공주님 노트북 (opencode, `upstage/solar-pro4`) | 1분 28초 | Read 20 · Glob 3 · Write 1 (합 24) | 없음 | 실행 뒤 별도 통과 |
| 2차 | 미실행 | | | | | |

`check_numbers` 열의 "실행 뒤 별도 통과"는 Solar가 그 도구를 돌렸다는 뜻이 아니다.
Solar는 문장만 써 넣었고, 공주님이 그 뒤에 WSL에서 `check_numbers.py`를 따로 돌려
통과를 확인했다. 소요 1분 28초는 Solar 실행만의 시간이다.

**외부 모델 재실행이 없다는 것이 핵심이다.** 경로·조건·수율·그림·숫자는 이미
뼈대에 들어 있으므로, 이 하네스는 파일을 읽고 문장만 써 넣는다. 1분 28초라는
소요 시간과 Write 1회(전체 24회 중)가 그 설계를 그대로 보여 준다. 같은 작업을 3.1의 하네스로
하면 숫자는 같고 문장만 달라져야 한다.

1차 결과를 읽고 고친 것은 다음과 같다. 전부 보고서 파일이 아니라 스킬 쪽을 고쳤다.

| 1차에서 발견한 것 | 어디를 고쳤나 |
|---|---|
| 문장이 뼈대보다 25 % 길어져 20쪽을 넘길 뻔함 | `references/writing_style.md`에 분량 상한(뼈대의 120 %) 추가 |
| 종결어미가 평서형("~한다")이었음 | 같은 파일의 기본 어조를 명사형(~함/~임/~됨)으로 변경 |
| 2절 모델 표의 SynthEx 상태가 6.2절과 모순 | `imatinib/tool_status.json`을 읽어 노트북 실측 상태가 이기도록 변경 |
| 트리 캡션이 "예상 수율"을 언급 | `make_report.py`의 캡션 문구 수정 |
| 그림 10·11의 대체텍스트가 중간에 잘림 | `make_report.py`의 문장 분리 규칙 수정 (`73.14`의 마침표에서 끊기던 문제) |
| "토크나이저 문제는 아니다"가 두 번 | `make_report.py`가 붙이던 접두사 제거 |

2차 실행은 이 수정을 반영한 뼈대로 돌린다. 같은 표의 2차 행을 채우고, 1차와
2차의 문장을 비교해 무엇이 달라졌는지 적는다.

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
