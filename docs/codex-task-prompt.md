# Codex에 넘길 작업 프롬프트 (학교 PC / WSL 전용)

아래 블록을 그대로 Codex에 붙여넣으면 된다.
클라우드 쪽에서는 할 수 없고 학교 PC에서만 되는 일만 모았다.

- 6개 도구를 실제로 설치·실행 (가중치 호스트가 클라우드에서 막혀 있음)
- MOPAC PM6 계산 (MOPAC 실행파일이 학교 PC에만 있음)
- EPI Suite 끓는점·녹는점 (Windows 프로그램)
- Jmol 3D 접근성 (Jmol이 학교 PC에 설치되어 있음)
- 하네스 비교 (opencode + Solar Pro 4 세션이 학교 PC에 있음)

---

## 작업 1 — 6개 도구로 이마티닙 실행

````text
너는 Ubuntu WSL에서 작업한다. conda는 ~/miniforge3 에 있다.
모든 셸 세션에서 먼저 `source ~/miniforge3/etc/profile.d/conda.sh` 를 실행한다.

목표: 이마티닙에 대해 6개 도구를 각각 실행하고 결과를 파일로 남긴다.

대상 분자
  이름: 이마티닙 (imatinib)
  SMILES: Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1

결과는 전부 ~/synthesis-final/runs/imatinib-school/ 아래에 저장한다.
없으면 만든다: mkdir -p ~/synthesis-final/runs/imatinib-school

원칙 (반드시 지킬 것)
  - API 키는 환경변수로만 받는다. 어떤 파일에도 키 값을 쓰지 않는다.
  - 경로를 코드에 하드코딩하지 않는다. 위의 출력 디렉터리를 변수로 둔다.
  - 실패하면 다른 모델로 바꿔서 재시도하지 않는다. 실패를 그대로 기록한다.
  - 모르는 값은 "미확인"으로 적는다. 추측해서 채우지 않는다.
  - 실패한 항목은 ~/synthesis-final/docs/failures.md 에 아래 형식으로 추가한다:

      ## {도구 이름} — {날짜}
      실패 항목:
      단계:
      실행한 명령:
      원문 오류:
      영향:
      대안:

--- 1) AiZynthFinder ---
conda activate aizynth-env
cd ~
echo "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1" > ~/synthesis-final/runs/imatinib-school/target.smi
aizynthcli --config ~/aizynth_data/config.yml \
  --smiles ~/synthesis-final/runs/imatinib-school/target.smi \
  --output ~/synthesis-final/runs/imatinib-school/aizynth_routes.json \
  2>&1 | tee ~/synthesis-final/runs/imatinib-school/aizynth.log

끝나면 aizynth.log 에서 "is solved" 와 "precursors in stock" 줄을 찾아
~/synthesis-final/runs/imatinib-school/aizynth_summary.md 에 적는다.
경로가 나왔으면 상위 3개 경로의 단계별 반응 SMILES와 템플릿 확률도 적는다.

--- 2) SynthEx ---
cd ~/synthex
source .venv/bin/activate   (없으면 uv sync --python 3.11 --frozen 먼저)

키 없이 되는 것부터 한다:
  uv run synthex reaction validate examples/reactionjson/bond-break.json
  uv run synthex route validate examples/routejson/two-step-route.json
  uv run python demo/run_demo.py --output runs/check
  uv run synthex validate-run runs/check

GEMINI_API_KEY 환경변수가 설정되어 있으면 실제 분자도 돌린다:
  uv run --env-file .env synthex plan 'Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1' \
    --target-id imatinib \
    --config configs/synthex.manuscript.yml \
    --output ~/synthesis-final/runs/imatinib-school/synthex

키가 없으면 돌리지 말고 failures.md 에 "SynthEx: LLM 백엔드 자격증명 없음,
코드가 Gemini 클라이언트만 지원" 으로 기록한다. 키를 만들어 넣지 않는다.
출력은 synthex_summary.md 에 정리한다.

--- 3) ASKCOS context_recommender ---
conda activate context-env
cd ~/context_recommender
nohup uvicorn app.main:app --host 0.0.0.0 --port 9901 > server.log 2>&1 &
sleep 40
curl -s -X GET 0.0.0.0:9901/health

health 가 응답하면, 아래 세 반응에 대해 각각 질의한다.
(이마티닙 경로의 세 단계다)

  단계1 N-알킬화:
    CN1CCNCC1.O=C(O)c1ccc(CBr)cc1>>CN1CCN(Cc2ccc(C(=O)O)cc2)CC1
  단계2 아마이드 커플링:
    CN1CCN(Cc2ccc(C(=O)O)cc2)CC1.Cc1ccc(N)cc1N>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N
  단계3 SNAr:
    Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N.Clc1nccc(-c2cccnc2)n1>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1

  각 반응마다:
    curl http://0.0.0.0:9901/api/v2/condition/FP \
      --header "Content-Type: application/json" \
      --request POST \
      --data '{"smiles": "<위 반응 SMILES>", "reagents": [], "n_conditions": 3}'

응답을 ~/synthesis-final/runs/imatinib-school/askcos_conditions.json 에 모아 저장한다.
**온도는 켈빈이다. 섭씨로 바꿔서(°C = K − 273.15) 같이 적는다.**
다 끝나면 서버를 내린다: pkill -f "uvicorn app.main:app"

--- 4) Parrot ---
conda activate parrot_cpu_env
cd ~/Parrot
위 세 반응 SMILES를 한 줄에 하나씩 넣은 파일을 만든다:
  ~/synthesis-final/runs/imatinib-school/parrot_input.txt

python inference.py \
  --config_path configs/config_inference_use_uspto.yaml \
  --input_path ~/synthesis-final/runs/imatinib-school/parrot_input.txt \
  --output_path ~/synthesis-final/runs/imatinib-school/parrot_uspto.csv \
  --num_workers 2 --inference_batch_size 8 --gpu -1

온도 예측은 Reaxys 설정이 더 적합하다고 저자가 밝혔으므로 한 번 더 돌린다:
  --config_path configs/config_inference_use_reaxys.yaml
  --output_path ~/synthesis-final/runs/imatinib-school/parrot_reaxys.csv

--- 5) Yield-BERT (rxn_yields) ---
conda activate yields
체크포인트: ~/rxn_yields/trained_models/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10

주의: 이 체크포인트는 Buchwald-Hartwig 평판 실험으로만 학습되었다.
이마티닙 경로의 세 단계는 N-알킬화·아마이드 커플링·SNAr 이고, 학습 반응군이 아니다.
그러므로 **수율 숫자를 내지 말고** "적용범위 밖 — 예측하지 못함" 으로 기록한다.
억지로 숫자를 뽑아 보고서에 넣지 않는다.

대신 체크포인트가 제대로 동작하는지만 확인한다. 저장소의 스크립트를 쓴다:
  python ~/synthesis-final/skills/synthesis-route-report/scripts/yields/validate_rxn_yields.py \
    ~/rxn_yields/data/Buchwald-Hartwig/Dreher_and_Doyle_input_data.xlsx \
    ~/rxn_yields/trained_models/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10 \
    FullCV_01

  R² 가 0.948 근처로 나와야 정상이다. 결과 JSON 경로를 기록한다.

--- 6) DRFP ---
conda activate drfp-env
python -c "
from drfp import DrfpEncoder
rxns = [
 'CN1CCNCC1.O=C(O)c1ccc(CBr)cc1>>CN1CCN(Cc2ccc(C(=O)O)cc2)CC1',
 'CN1CCN(Cc2ccc(C(=O)O)cc2)CC1.Cc1ccc(N)cc1N>>Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N',
]
for r in rxns:
    fp = DrfpEncoder.encode([r])[0]
    print(len(fp), int(fp.sum()))
"

수업에서 쓴 AZ ELN 자료(az-2048-3-true.pkl.gz)를 찾으면 그 위치를 기록한다.
못 찾으면 "미확인" 으로 적는다. 다른 자료로 대체하지 않는다.

--- 마무리 ---
~/synthesis-final/runs/imatinib-school/RESULTS.md 를 만들고 도구별로 한 절씩 적는다:
  - 실행한 명령 (그대로)
  - 성공/실패
  - 핵심 결과 (경로 수, 조건, 수율, 지문 비트 수 등)
  - 걸린 시간
그리고 git add / commit 한다. 커밋 메시지: "add school-PC run results for imatinib"
키가 들어간 파일(.env 등)은 절대 커밋하지 않는다.
````

---

## 작업 2 — MOPAC PM6 pKa (O–H만)

````text
학교 PC의 MOPAC으로 이마티닙과 그 전구체의 PM6 계산을 한다.

먼저 MOPAC 실행파일 경로를 찾아서 기록한다 (which mopac 또는 Windows 설치 경로).
못 찾으면 failures.md 에 "MOPAC 실행파일 경로 미확인" 으로 적고 중단한다.

대상
  이마티닙: Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1
  전구체 3개 (runs/imatinib-school/target.smi 와 같은 경로의 파일 참고)

절차
 1. RDKit으로 3D 구조를 만들고 MMFF로 최적화한 뒤 .mop 입력을 쓴다.
    키워드: PM6 EF PRECISE GNORM=0.1 CHARGE=0 SINGLET
 2. 수용액 효과가 필요한 계산에는 EPS=78.4 를 추가한다.
 3. 중성형과 탈양성자형(짝염기)을 각각 계산하고 생성열 차이를 구한다.

**pKa 는 O–H 자리에 대해서만 계산한다.**
이마티닙에는 O–H 가 없으므로 "해당 없음" 으로 적는다.
N–H 자리는 **"계산 불가"** 로 적는다. PM6 로 N–H pKa 를 내지 않는다.
(수업에서 아스피린·아세트아미노펜으로 한 것과 같은 기준이다.
 ~/synthesis-final/MOPAC_7_structures/pka_pm6/pKa_summary.csv 참고)

출력
  ~/synthesis-final/runs/imatinib-school/mopac/ 아래에 .mop/.out/.arc 전부
  ~/synthesis-final/runs/imatinib-school/mopac/summary.csv
    열: molecule, state, heat_of_formation_kcal, homo_eV, lumo_eV, dipole_debye, note
  실패한 계산은 failures.md 에 원문 오류와 함께 적는다.
````

---

## 작업 3 — EPI Suite 끓는점·녹는점 대 반응온도

````text
EPI Suite (Windows) 로 이마티닙 경로의 모든 물질에 대해
끓는점(BP)과 녹는점(MP)을 추정한다.

대상 물질 (SMILES)
  CN1CCNCC1
  O=C(O)c1ccc(CBr)cc1
  CN1CCN(Cc2ccc(C(=O)O)cc2)CC1
  Cc1ccc(N)cc1N
  Clc1nccc(-c2cccnc2)n1
  Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N
  Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1

EPI Suite 접근 방식(GUI / 배치 / 웹)을 먼저 확인하고 그 방식을 기록한다.
확인이 안 되면 failures.md 에 "EPI Suite 접근 방식 미확인" 으로 적고 중단한다.
대체 추정식으로 바꿔치기하지 않는다.

출력
  ~/synthesis-final/runs/imatinib-school/episuite/estimates.csv
    열: smiles, name, bp_c, mp_c, method, note

그리고 해석을 한 문단 쓴다 (episuite/interpretation.md):
  각 단계의 권장 반응온도와 비교해서,
  반응온도에서 그 물질이 고체인지 액체인지 기화하는지,
  고체로 석출되면 교반·전환율에 어떤 문제가 생기는지.
  단계별 권장 온도는 runs/imatinib-school/RESULTS.md 와
  skill 의 조건 추천 결과를 참고한다.
````

---

## 작업 4 — Jmol 3D 접근성

````text
Discovery Studio Visualizer 대신 Jmol 을 쓴다.
Jmol 은 ~/synthesis-final/mopac/mopac-class/Jmol-manual/jmol-16.4.23/ 에 있고
프로젝트 파일에도 Jmol-16.4.23-binary.zip 이 올라와 있다.

목표: 이마티닙 3단계 SNAr 반응의 반응점 접근성을 본다.
  친핵체: Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1N 의 아닐린 질소
  친전자체: Clc1nccc(-c2cccnc2)n1 의 C2 (염소가 붙은 탄소)

절차
 1. RDKit 으로 두 분자의 3D 구조를 만들고 MMFF 최적화한 뒤 .sdf 로 저장한다.
 2. 반응점 원자의 노출 정도를 잰다. 둘 중 하나 이상:
    - 반응점을 중심으로 반경 5 Å 안의 중원자 개수
    - 해당 원자의 용매접근표면적(SASA)
 3. Jmol 로 열어서 반응점이 가려져 있는지 스크린샷을 찍는다.
    jmol.sh 로 .sdf 를 열고, 반응점 원자를 spacefill 로 강조한다.

출력
  ~/synthesis-final/runs/imatinib-school/geometry/*.sdf
  ~/synthesis-final/runs/imatinib-school/geometry/accessibility.csv
    열: molecule, reactive_atom_index, element, neighbors_within_5A, sasa_A2, note
  ~/synthesis-final/runs/imatinib-school/geometry/*.png  (Jmol 스크린샷)
  해석 한 문단: 접근성이 좋은지, 입체 장애가 수율을 깎을 것으로 보이는지.
````

---

## 작업 5 — 하네스 비교

````text
같은 SKILL.md 파일을 서로 다른 하네스에 주고 결과물이 어떻게 달라지는지 본다.
skill 파일은 ~/synthesis-final/skills/synthesis-route-report/SKILL.md 다.

하네스 (가능한 것만)
  - opencode + Solar Pro 4   (학교 PC에 이미 설정되어 있음:
                              C:\Users\DS\.config\opencode\opencode.json)
  - Codex
  - 그 외 접근 가능한 것

각 하네스에 동일하게 넣을 지시:
  "skills/synthesis-route-report/SKILL.md 를 읽고 그 절차대로
   이마티닙에 대한 합성 보고서를 작성하라.
   SMILES: Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(-c2cccnc2)n1"

기록할 것 (하네스마다)
  - 파이프라인 스크립트를 실제로 실행했는가, 아니면 추론만 했는가
  - evidence.md 를 읽었는가
  - 보고서에 구조 이미지를 넣었는가
  - 숫자에 출처를 붙였는가
  - 돌지 않은 모델을 돌았다고 썼는가 (환각 여부)
  - 분량, 걸린 시간

출력
  ~/synthesis-final/docs/harness-comparison.md
  각 하네스의 보고서 원본도 ~/synthesis-final/runs/harness/{하네스이름}/ 에 저장한다.
````

---

## 공통 주의

- API 키는 환경변수로만. 채팅, SKILL.md, `.env`, 저장소 어디에도 값을 쓰지 않는다.
- 실패를 다른 모델로 덮지 않는다. 실패는 `docs/failures.md` 에 남긴다.
- 모르는 값은 "미확인". 추정값으로 채우지 않는다.
- 경로는 위의 디렉터리 변수를 쓰고 코드에 박지 않는다.
