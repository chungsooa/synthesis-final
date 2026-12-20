# 보고서

| 파일 | 내용 |
|---|---|
| `imatinib-보고서.docx` | 20쪽. 어느 모델이 문장을 썼는지는 보고서 첫 쪽의 '문장 작성' 줄에 적힌다 |
| `imatinib-보고서.pdf` | 같은 내용의 PDF |
| `imatinib-보고서.md` | 보고서 원본 Markdown |
| `imatinib-보고서.scaffold.md` | 문장을 채우기 전의 뼈대. 표·그림·숫자는 이미 들어 있고 문장 자리 30개가 비어 있다 |

## 경로 1은 실제 모델 출력이다

경로 1은 집 노트북 WSL에서 AiZynthFinder 4.4.1을 실제로 돌려 얻은 2단계 경로다.
조건은 ASKCOS context_recommender와 Parrot, 수율 판정은 Yield-BERT의 실제 출력이다.
원본은 저장소의 `imatinib/raw/`에 그대로 있고, `--measured imatinib`으로 파이프라인에
들어간다. 경로 2·3은 모델 가중치 없이도 돌아가는 내장 템플릿 플래너의 대조군이다.
여섯 모델 중 SynthEx 하나만 미수행이며 사유는 `docs/failures.md`에 있다.

## 이 보고서가 만들어진 방식

표, 그림, 숫자, 출처 표기는 전부 파이프라인이 생성했다. 작성 모델이 만든 것이 아니다.
작성 모델이 쓴 것은 `> **[WRITE n]**`로 표시된 30개 자리의 문장뿐이다. 첫 쪽의 '문장 작성' 줄은 누가 썼는지를 그대로 적는다.

**제출본의 문장은 Solar Pro 4가 써야 한다.** 2026-12-16에 공주님 노트북의
opencode + `upstage/solar-pro4`로 1차 재생성을 돌렸고(Solar 실행 1분 28초, 그 뒤 WSL에서 `check_numbers.py`를 따로 돌려 통과),
그 결과를 읽고 나온 지적은 보고서가 아니라 스킬 쪽에 반영했다. 분량 상한과 명사형
종결어미는 `references/writing_style.md`에, 나머지는 `make_report.py`와
`imatinib/tool_status.json`에 들어갔다. 그러므로 **수정된 뼈대로 한 번 더 돌려야 한다.**

저장소에 들어 있는 `imatinib-보고서.md`는 제출본이며, 문장은 Solar Pro 4가
썼다. 어느 하네스에서 돌린 회차인지는 첫 쪽의 '문장 작성' 줄에 적혀 있고,
회차별 기록은 보고서 8.5절 표에 있다.

재생성은 둘 중 하나로 한다. 노트북의 opencode에 Solar가 설정되어 있으면 그쪽이
하네스 비교에도 쓰이므로 낫다. API로 직접 돌리려면 아래 한 줄이면 된다.

```bash
export UPSTAGE_API_KEY=...        # 환경변수로만. 파일이나 대화에 쓰지 않는다
python3 skills/synthesis-route-report/scripts/solar_write.py \
  --in  report/imatinib-보고서.scaffold.md \
  --out report/imatinib-보고서.md
```

표와 숫자와 그림은 뼈대에 이미 들어 있으므로 바뀌지 않는다. 문장만 Solar Pro 4의 것이 된다.
`solar_write.py`는 머리말의 '문장 작성' 줄도 고쳐, 어느 모델이 어느 하네스에서 언제 썼는지를
찍는다. opencode처럼 다른 하네스로 채웠다면 그 줄은 아직 '초안'이므로 한 번 더 돌린다.

```bash
python3 skills/synthesis-route-report/scripts/stamp_writer.py \
  --report report/imatinib-보고서.md --model "Solar Pro 4" --harness "opencode 2.6.1"
```

## 자리 밖의 줄이 바뀌지 않았는지 검사

작성 모델은 `> **[WRITE n]**` 자리만 고쳐야 한다. 4차 실행에서 모델이 생성된 문장의
"모델 수율이 없다"를 "있다"로 바꿔 사실을 뒤집은 적이 있다. 숫자가 그대로라
`check_numbers.py`로는 잡히지 않으므로 아래를 함께 돌린다.

```bash
python3 skills/synthesis-route-report/scripts/check_generated.py \
  --scaffold report/imatinib-보고서.scaffold.md --report report/imatinib-보고서.md
```

걸리면 `--fix`를 붙여 뼈대의 줄로 되돌린다. 보고서를 손으로 고치지 않는다.
뼈대에 줄이 새로 생긴 경우(표에 회차를 한 줄 더한 경우 등)에도 `--fix`가 그 자리에
넣는다. 이 검사는 보고서를 보기 전에 뼈대가 `<뼈대>.sha256`의 지문과 같은지부터
확인한다. 다르면 뼈대 자체가 바뀐 것이므로 대조하지 않고 멈춘다.

실행 결과와 반대로 쓴 문장도 따로 본다. 4차 실행은 "적용범위 안이라 모델 수율을 비교할 수
없다"고 썼는데, 사실은 적용범위 밖이라 수율이 없는 것이라 원인과 결과가 뒤집혀 있었다.

```bash
python3 skills/synthesis-route-report/scripts/check_claims.py \
  --report report/imatinib-보고서.md --results runs/imatinib/results.json
```

**제출 전에는 세 검사를 모두 돌린다.** 숫자(`check_numbers`), 자리 밖 줄
(`check_generated`), 결과와 어긋나는 주장(`check_claims`)은 서로 다른 것을 본다.

## 문장이 어색할 때

**보고서 파일을 직접 고치지 않는다.** `skills/synthesis-route-report/references/writing_style.md`를
고치고 위 명령을 다시 돌린다. 이 과제는 그 경로로 글이 바뀌는지를 채점한다.

## 다시 만드는 전체 절차

```bash
export DRFP_MODEL_DIR=$PWD/models
export RXN_YIELDS_CHECKPOINT=<체크포인트 경로>    # 없으면 생략, 그러면 '미실행'으로 기록된다
R=runs/imatinib
S=skills/synthesis-route-report/scripts

python3 -W ignore $S/run_pipeline.py \
  --smiles "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1" \
  --name "이마티닙" --out $R --max-depth 7 --max-routes 3 --max-expansions 30000 \
  --measured imatinib      # ← 집 노트북에서 실제로 돌린 출력. 이게 경로 1이 된다
python3 -W ignore $S/extras/episuite_estimate.py  --results $R/results.json --out $R/episuite \
  --episuite-lookup extra/episuite_lookup.json   # 값이 적힌 행만 EPI Suite 조회값을 쓴다
MOPAC_EXE=$(which mopac) \
python3 -W ignore $S/extras/mopac_runner.py       --results $R/results.json --out $R/mopac
# conda install -c conda-forge mopac 으로 넣는다. 없으면 .mop 입력만 만들어진다
python3 -W ignore $S/extras/accessibility_3d.py   --results $R/results.json --out $R/geometry
python3 -W ignore $S/extras/atom_mapping.py       --results $R/results.json --out $R/mapping
# RXNMapper 미설치면 '미실행'으로 기록되고 8.4절이 그 사실을 적는다
python3 -W ignore $S/figures.py --results $R/results.json \
  --episuite $R/episuite/estimates.json --mopac $R/mopac/summary.json \
  --models models --out $R/figures
python3 -W ignore $S/make_report.py --results $R/results.json \
  --figures $R/figures/figures.json --models models \
  --out report/imatinib-보고서.scaffold.md
# 문장 채우기 (위 참조), 그다음 점검
python3 $S/check_numbers.py --report report/imatinib-보고서.md \
  --results $R/results.json --models models --scaffold report/imatinib-보고서.scaffold.md
```

재현에 ASKCOS·AiZynthFinder·Parrot 서버는 필요 없다. `--measured imatinib`이
저장소의 `imatinib/`에 든 실제 실행 출력을 읽기 때문이다. 자세한 것은 SKILL.md 2.1절.

## docx로 바꾸기

**`report/` 디렉터리 안에서** 실행한다. 이미지 경로가 그 기준이다.

```bash
cd report
pandoc -f markdown-implicit_figures imatinib-보고서.md \
  -o imatinib-보고서.docx \
  --reference-doc=../skills/synthesis-route-report/assets/reference.docx
libreoffice --headless --convert-to pdf --outdir . imatinib-보고서.docx
```

`-f markdown-implicit_figures`를 빼면 그림 캡션이 두 번 나온다.
`--reference-doc`을 빼면 여백과 글자 크기가 커져 20쪽 제한을 넘는다.
`--toc`는 쓰지 않는다. pandoc이 넣는 목차는 Word가 열 때만 채워지고 PDF로는 빈 제목만 남는다.

## EPI Suite 값을 직접 넣으려면

`extra/episuite_lookup.template.json`을 `extra/episuite_lookup.json`으로 복사해 값을 채우고,
위 명령에 `--episuite-lookup extra/episuite_lookup.json`을 준다. 채운 화학종만 그 값을 쓰고
나머지는 대체 추정을 그대로 쓴다. 보고서 표의 `source` 열이 어느 쪽인지 알려 준다.

## 수율에 대한 원칙

아홉 단계 전부가 수율 모델의 적용범위 밖이라 **전체 수율을 내지 않는다.** 반응군 전형값은
`references/class_priors.json`에 출처와 함께 있고, 보고서에서는 "모델 출력이 아니다"라고
표시한 별도 표에만 나온다. 그림과 트리 라벨에는 넣지 않는다.

## EPI Suite 조회 파일

`extra/episuite_lookup.json`은 EPIWEB(EPI Suite v4.11)에서 손으로 조회한 값을 담는다.
한 번에 한 종씩 채워도 된다. `bp_c`와 `mp_c`가 `null`인 행은 조회 전이라는 뜻이고,
그 화학종은 계속 대체 추정(Joback + Stein-Brown)을 쓴다. 8.1절 표의 **출처** 열이
행마다 `EPI Suite 조회`인지 `대체 추정`인지를 말하고, 조회값과 추정이 섞여 있을 때만
그림 12에서 조회값인 화학종 이름 뒤에 `†`가 붙는다. 조회값과 대체 추정이 둘 다 있는 화학종은 그 차이가
`runs/*/episuite/estimates.json`의 `surrogate_gap_bp_c`·`surrogate_gap_mp_c`에 남고,
8.1절 표 아래 한 줄로 나온다.

조회 순서는 EPIWEB에서 SMILES를 넣고 MPBPWIN 구간의 Boiling Pt·Melting Pt 줄을 읽는 것이다.
`Exper. database match` 줄이 보이면 그 값이 실측값이므로 `measured_or_estimated`를
`measured`로 바꾼다. 화면에 나온 값을 그대로 적고, 신뢰 범위 경고가 있으면 그것도 적는다.
