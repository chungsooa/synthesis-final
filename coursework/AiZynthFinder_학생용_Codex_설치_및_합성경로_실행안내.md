# AiZynthFinder 실습: 학생 준비 및 Codex 실행 지시문

## 학생이 먼저 할 일

1. 교수자가 공유한 `aizynthfinder-course-assets.zip`과 이 MD 파일을 다운로드합니다. ZIP 파일명은 바꾸지 않습니다.
2. GitHub 저장소를 이미 내려받았다면 해당 폴더를 Codex 작업 폴더로 엽니다. ZIP으로 받은 저장소는 먼저 압축을 해제합니다. 저장소를 아직 받지 않았다면 실습용 빈 폴더를 Codex에서 엽니다.
3. 공유받은 `aizynthfinder-course-assets.zip`을 그 작업 폴더에 넣습니다. 모델을 별도로 다운로드할 필요는 없습니다.
4. Codex에 이 MD 파일을 첨부하고 다음과 같이 요청합니다.

> 첨부한 MD의 ‘Codex 실행 지시문’을 순서대로 실행해 주세요. 설치 확인에서 멈추지 말고 아스피린의 solved 합성 경로와 결과 파일까지 생성해 주세요.

이 ZIP에는 모델·템플릿·stock 데이터만 포함됩니다. Python, AiZynthFinder 및 의존 패키지 설치에는 인터넷이 필요합니다. Colab 전용 안내가 아니라 로컬 PC의 Codex 실행용입니다.

## Codex 실행 지시문

당신은 학생 PC에서 AiZynthFinder 실습을 설치하고 실행하는 에이전트입니다. 아래 순서를 따르세요. 작업 계획만 설명하고 종료하지 마세요. 최종 목표는 아스피린의 실제 모델 예측 경로를 파일로 저장하고 학생에게 보여주는 것입니다.

### 1. 작업 폴더와 저장소 확인

- 현재 작업 폴더와 바로 아래 폴더를 확인하세요. 관련 AGENTS.md가 있으면 읽으세요.
- 기존 AiZynthFinder 저장소는 `pyproject.toml`과 `aizynthfinder/` 패키지 폴더가 함께 있는 위치로 확인하세요. `aizynthfinder-master`, `aizynthfinder-main`처럼 ZIP에서 추출한 폴더명도 허용하세요.
- 저장소가 있으면 그 폴더를 `REPO`로 사용하세요. 기존 변경을 삭제하거나 git reset/pull을 실행하지 마세요.
- 저장소가 없으면 현재 작업 폴더 아래에 `git clone https://github.com/MolecularAI/aizynthfinder.git`을 실행하고 생성된 폴더를 `REPO`로 사용하세요. Git이 없으면 동일한 공식 저장소의 GitHub 소스 ZIP을 다운로드하고 압축을 풀어 `REPO`를 정하세요.
- 저장소 소스는 실습 작업 공간입니다. 아래에서는 검증한 PyPI 버전을 설치합니다. `pip install -e .` 또는 최신 저장소의 개발용 의존성 설치로 대체하지 마세요.

### 2. 공유 ZIP 배치 및 검증

- 현재 작업 폴더와 `REPO`에서 `aizynthfinder-course-assets.zip`을 찾으세요. 없으면 다운로드 폴더에서 이 정확한 파일명만 확인하세요. 그래도 없으면 필요한 ZIP의 위치를 학생에게 물으세요.
- ZIP 안의 경로가 절대 경로나 `..`를 포함하지 않는지 확인한 뒤 `REPO`에 압축을 해제하세요.
- 같은 이름의 파일이 이미 있으면 manifest 해시와 비교하세요. 일치하면 재사용하고, 불일치하면 기존 파일을 별도 백업한 뒤 ZIP의 파일을 사용하세요.
- 최종 구조는 다음과 같아야 합니다. `data/data`처럼 중복 폴더를 만들지 마세요.

```text
REPO/
  config-course.yml
  asset-manifest.json
  data/
    uspto_model.onnx
    uspto_unique_templates.csv.gz
    uspto_filter_model.onnx
    zinc_stock.hdf5
```

- `asset-manifest.json`의 각 파일에 대해 바이트 수와 SHA-256을 계산하여 비교하세요. 하나라도 다르면 실행하지 말고 ZIP 손상 또는 압축 해제 오류를 보고하세요.
- 이 실습에서는 `download_public_data`를 실행하지 마세요. 사용자 PC에 존재하지 않을 수 있는 `D:/class-preparation/data` 등의 강사 경로를 사용하지 마세요.

### 3. Python 환경 준비

- Conda가 있으면 `aizynth-course` 환경을 확인하세요. 없으면 아래 명령으로 만드세요. Conda가 PATH에 없으면 설치된 Miniforge/Miniconda의 실행 파일을 찾아 사용하세요.

```bash
conda create -y -n aizynth-course python=3.10 pip
conda run -n aizynth-course python -m pip install "aizynthfinder==4.4.1"
conda run -n aizynth-course python -m pip check
```

- 기존 `aizynth-course`가 Python 3.10이 아니면 기존 환경을 변경하지 말고 별도 `aizynth-course-py310` 환경을 만들고 이후 명령에도 그 이름을 사용하세요.
- Conda가 없지만 Python 3.10이 있으면 `REPO/.venv-aizynth` 가상환경을 만들고 해당 환경의 Python으로 동일 패키지 버전을 설치하세요. 시스템 전역 Python에 설치하지 마세요.
- 둘 다 없으면 Python 3.10 환경을 준비해야 한다고 정확히 알리고 플랫폼에 맞는 설치 방법으로 진행하세요. 관리자 권한이 필요한 단계는 사용자 환경에 맞게 처리하세요.
- 설치는 수 분 이상 걸릴 수 있습니다. 출력이 잠시 없다는 이유로 실패 판정을 내리거나 같은 pip 설치를 중복 실행하지 마세요. 실행 중인 프로세스를 끝까지 추적하고 종료 코드 및 로그 마지막 부분을 확인하세요.
- 오류 발생 시 실제 오류 메시지를 기준으로 수정하세요. 사전에 버전 충돌이라고 단정하지 마세요. 설치가 끝나면 버전 4.4.1, 핵심 클래스 import, `pip check` 결과를 확인하세요.

### 4. 실제 모델 실행

모든 명령의 작업 디렉터리를 `REPO`로 설정하세요. 설정의 상대 경로는 현재 작업 디렉터리를 기준으로 해석됩니다. 출력용 `course-results` 폴더를 만드세요.

먼저 `course-results/target.smi`에 `CC(=O)Oc1ccccc1C(=O)O` 한 줄을 UTF-8(BOM 없이)로 저장하세요. 통계가 포함된 JSON을 얻기 위해 문자열 대신 파일을 입력합니다.

Conda 환경을 사용했다면 다음 명령을 실행하세요.

```bash
conda run --no-capture-output -n aizynth-course aizynthcli --config config-course.yml --smiles course-results/target.smi --policy uspto --filter uspto --stocks zinc --output course-results/aspirin_routes.json
```

가상환경을 사용했다면 해당 환경의 `aizynthcli` 실행 파일로 동일한 인자를 전달하세요. 환경 이름을 변경했다면 명령에도 반영하세요.

- 표준 출력과 오류를 `course-results/run.log`에 저장하세요. 검색이 끝날 때까지 기다리세요.
- 모델·템플릿·필터·stock이 모두 로드되었는지 확인하세요. `Compounds in stock: 0`이면 성공으로 처리하지 마세요.
- import 성공이나 CLI 도움말 출력만으로 작업을 끝내지 마세요.

### 5. 경로 확인 및 학생용 결과 작성

`aspirin_routes.json`은 최상위 `data` 배열에 결과가 들어 있는 JSON입니다. Python으로 읽어 다음을 확인하세요.

```python
import json
from pathlib import Path
result = json.loads(Path('course-results/aspirin_routes.json').read_text(encoding='utf-8'))
row = result['data'][0]
assert row['is_solved'] is True
assert row['number_of_solved_routes'] > 0
solved = [tree for tree in row['trees'] if tree.get('metadata', {}).get('is_solved') is True]
assert solved, '저장된 solved 경로가 없습니다.'
Path('course-results/aspirin_top_route.json').write_text(
    json.dumps(solved[0], ensure_ascii=False, indent=2), encoding='utf-8'
)
```

- 선택한 경로 트리에서 `type: reaction` 노드의 자식 분자가 전구체이고 부모 분자가 생성물입니다. 트리를 재귀적으로 읽어 실제 반응 단계와 말단 전구체의 `in_stock` 값을 추출하세요.
- `course-results/결과요약.md`에 대상, 실제 검색 시간, solved 경로 수, 선택 경로의 각 단계, 전구체 SMILES, stock 여부, 사용한 버전과 실행 명령을 한국어로 작성하세요.
- 강사 PC에서는 `살리실산 + 아세트산 무수물 → 아스피린`의 1단계 경로가 나왔습니다. 이는 참고 결과이며, 학생 실행 결과에 없으면 이 경로를 복사하여 성공 결과로 제시하지 마세요. 경로 수와 시간도 강사 결과를 복사하지 마세요.
- solved는 설정된 stock을 기준으로 탐색이 끝났다는 뜻입니다. 실험 수율이나 반응 조건이 검증되었다고 표현하지 마세요.
- 경로를 찾지 못하면 실제 로그와 JSON을 보존하고 원인을 확인하세요. 오류 또는 미해결 상태를 숨기지 마세요.

### 6. 완료 보고

다음을 학생에게 간단히 보고하세요.

1. 사용한 저장소 경로와 Python 환경.
2. 네 데이터 파일의 해시 검증 결과.
3. 실제 `is_solved` 값 및 solved 경로 수.
4. 실제 출력에서 추출한 합성 경로.
5. `aspirin_routes.json`, `aspirin_top_route.json`, `결과요약.md`, `run.log`의 클릭 가능한 파일 경로.

## 강사용 참고

- 공유 ZIP은 약 292 MB이며 압축 해제한 네 데이터 파일은 합계 약 775 MB입니다. Python 환경 설치 용량은 별도입니다.
- ringbreaker 모델·템플릿과 PaRoutes 학습·평가 데이터는 포함하지 않았습니다.
- 강사 PC에서 AiZynthFinder 4.4.1과 Python 3.10으로 필터 및 ZINC stock을 사용하는 아스피린 검색이 성공했습니다. 모든 학생 운영체제 또는 Colab에서 검증한 것은 아닙니다.
- 공식 코드: https://github.com/MolecularAI/aizynthfinder
- 모델 출처: https://zenodo.org/records/7797465
- 템플릿 출처: https://zenodo.org/records/7341155
- stock 원본 다운로드: https://ndownloader.figshare.com/files/23086469
