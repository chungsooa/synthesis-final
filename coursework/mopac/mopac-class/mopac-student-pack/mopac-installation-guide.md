# MOPAC 설치 및 실행 가이드

AI유기합성학 양자역학 계산 실습용

대상: Windows 10/11, Intel/AMD 64비트 PC. macOS, Windows ARM, 학교 관리 PC는 이 안내의 실기 검증 대상이 아니다. 설치 파일은 수업 전에 다운로드한다. Codex CLI는 선택 사항이며 아래 명령만으로 실습할 수 있다.

## 목표

Miniforge 환경에 MOPAC을 설치하고, 물 분자의 PM7 geometry optimization 계산이 정상적으로 끝나는지 확인한다.

## 1. Miniforge 설치

이미 Miniforge/Miniconda/Anaconda가 있으면 다시 설치하지 말고 해당 Prompt에서 `conda --version`을 확인한 뒤 2절로 간다. PowerShell을 사용하려면 아래의 `conda init powershell` 단계도 확인한다.

Windows PowerShell을 열고 다음 명령을 실행한다.

```powershell
winget install --id CondaForge.Miniforge3 --exact --source winget `
  --accept-package-agreements --accept-source-agreements
```

`winget`이 없거나 다운로드가 멈추면 [Miniforge 공식 설치 페이지](https://github.com/conda-forge/miniforge#install)의 Windows x86_64 설치 파일을 내려받아 실행한다. `Just Me`를 선택하고 설치 경로를 기록한다. PATH 추가와 기본 Python 등록은 필요 없다. 설치 경로는 공백·한글이 없는 경로를 권장한다.

설치가 끝나면 시작 메뉴에서 **Miniforge Prompt**를 열고 아래 한 줄을 실행한다. 이 명령은 PowerShell에서 `conda activate`를 사용할 수 있도록 사용자 프로필을 설정한다.

```text
conda init powershell
```

그런 다음 PowerShell을 완전히 닫고 새로 연다. 이후 코드 블록은 모두 PowerShell 기준이다.

확인:

```powershell
conda --version
```

`conda`가 인식되지 않으면 다음 명령을 실행한 후 다시 확인한다.

```powershell
& "$HOME\miniforge3\shell\condabin\conda-hook.ps1"
conda --version
```

## 2. MOPAC 환경 만들기

먼저 기존 환경 이름을 확인한다.

```powershell
conda env list
```

`mopac-env`가 **없는 경우에만** 아래 생성 명령을 실행한다. 이미 있으면 생성 명령을 건너뛰고 활성화 후 버전을 확인한다.

```powershell
conda create -n mopac-env --override-channels -c conda-forge mopac=23.2.5 python=3.12 -y
conda activate mopac-env
```

설치 확인:

```powershell
where.exe mopac
conda list mopac
python --version
```

이번 실습은 MOPAC 23.2.5와 Python 3.12를 지정한다. 다운로드 크기와 설치 시간은 PC 및 패키지 캐시에 따라 달라진다. 같은 이름의 환경이 이미 있으면 생성 명령을 반복하지 말고 `conda activate mopac-env` 후 버전을 확인한다. 기존 환경의 교체·삭제 질문에는 동의하지 말고 조교에게 문의한다.

## 3. 테스트 계산

실습 폴더를 만들고 이동한다. 이후 명령은 이 폴더에서 실행한다.

```powershell
New-Item -ItemType Directory -Force "$HOME\mopac-class" | Out-Null
Set-Location "$HOME\mopac-class"
```

아래 블록 전체를 복사하면 `water.mop`가 생성된다. 같은 이름의 입력 파일은 덮어쓴다. 세 번째 빈 줄도 입력 형식의 일부이므로 유지한다.

```powershell
@'
PM7
Water geometry optimization test

  O    0.00000000  0    0.00000000  0    0.00000000  0
  H    0.95720000  1    0.00000000  0    0.00000000  0
  H   -0.23998720  1    0.92662720  1    0.00000000  0
'@ | Set-Content -Encoding ascii water.mop
```

파일이 있는 폴더에서 실행한다.

```powershell
mopac water.mop
```

정상 실행되면 같은 폴더에 `water.out`과 `water.arc`가 생성된다. `water.out`에서 다음 문구를 찾는다.

```text
JOB ENDED NORMALLY
```

```powershell
Get-Item water.out, water.arc
Select-String -Path water.out -Pattern 'JOB ENDED NORMALLY','FINAL HEAT OF FORMATION'
```

파일이 있다는 사실만으로 성공을 판단하지 않는다. 출력의 정상 종료와 최종 heat of formation을 확인한다.

## 4. Codex CLI로 진행하기

Codex CLI에서 다음과 같이 요청할 수 있다.

```text
이 가이드에 따라 별도 conda 환경에 MOPAC 23.2.5와 Python 3.12를 설치하고,
실습 폴더에서 water.mop 테스트 계산을 실행해줘.
설치 전에 현재 conda와 mopac 설치 여부를 확인하고, 기존 환경은 변경하지 말아줘.
마지막에 JOB ENDED NORMALLY가 출력되었는지 확인해줘.
```

Codex CLI가 설치 명령을 실행하더라도 Windows의 설치 확인, 보안 경고, 권한 요청은 학생이 직접 승인해야 할 수 있다.

## 5. 이미 Miniconda가 설치된 경우

Miniforge를 다시 설치할 필요가 없다. 2절에서 기존 환경 이름을 확인한 뒤 같은 설치 명령을 사용한다. 3절의 `water.mop` 파일을 먼저 준비하고 그 폴더에서 실행한다.

```powershell
conda create -n mopac-env --override-channels -c conda-forge mopac=23.2.5 python=3.12 -y
conda activate mopac-env
mopac water.mop
```

## 6. 자주 발생하는 문제

### `conda`를 찾을 수 없음

PowerShell을 새로 열거나 다음을 실행한다.

```powershell
& "$HOME\miniforge3\shell\condabin\conda-hook.ps1"
```

설치 위치가 다르면 실제 설치 경로로 바꾼다. 스크립트 실행 정책 오류가 나면 Miniforge Prompt에서 `conda activate mopac-env`와 `mopac water.mop`를 실행할 수 있다. 학교 PC의 정책 변경은 조교에게 문의한다. PowerShell의 `@' ... '@` 파일 생성 문법은 Miniforge Prompt에서 사용할 수 없으므로 제공된 `.mop` 파일을 복사한다.

### `mopac`을 찾을 수 없음

환경을 활성화했는지 확인한다.

```powershell
conda activate mopac-env
where.exe mopac
```

### `.mop` 파일이 실행되지 않음

현재 폴더와 파일 확장자를 확인한다.

```powershell
Get-Location
Get-ChildItem *.mop
```

## 참고

- MOPAC 공식 Conda 설치 안내: https://openmopac.net/download/condaforge/
- MOPAC 공식 웹사이트: https://openmopac.net/

## 7. Molecular orbital (MO) 시각화

MOPAC의 electronic structure 계산 결과에서 molecular orbital을 확인한다. 다음 항목을 준비한다.

- MOPAC: electronic structure 계산과 MO 데이터 생성
- 데스크톱 Jmol: `.mgf`의 molecular orbital isosurface 표시
- Java 21 runtime: 데스크톱 Jmol 실행
- 수업에서 별도로 제공하는 `Jmol-classroom` 폴더

### 시각화용 MOPAC 입력

MOPAC 공식 키워드 목록에서 확인된 기본 키워드를 사용한다.

| 키워드 | 목적 |
|---|---|
| `PM7` | PM7 semiempirical Hamiltonian 사용 |
| `OPT` | 모든 원자 좌표의 geometry optimization flag 활성화 |
| `GRAPHF` | 데스크톱 Jmol용 `.mgf` 파일 생성 |

아래 블록 전체를 복사하여 `water-mo.mop`를 만든다.

```powershell
@'
PM7 OPT GRAPHF
Molecular orbital visualization test

  O    0.00000000  0    0.00000000  0    0.00000000  0
  H    0.95720000  1    0.00000000  0    0.00000000  0
  H   -0.23998720  1    0.92662720  1    0.00000000  0
'@ | Set-Content -Encoding ascii water-mo.mop
```

실행:

```powershell
conda activate mopac-env
mopac water-mo.mop
```

다음 파일이 생성되는지 확인한다.

- `water-mo.out`: electronic structure 계산 결과와 heat of formation
- `water-mo.arc`: geometry optimization 결과 구조
- `water-mo.mgf`: 데스크톱 Jmol용 분자 및 MO 데이터

```powershell
Get-Item water-mo.out, water-mo.arc, water-mo.mgf
Select-String -Path water-mo.out -Pattern 'JOB ENDED NORMALLY','FINAL HEAT OF FORMATION'
```

### Java 21과 `Jmol-classroom` 준비

Java 21 runtime을 설치한다. 수업에서 제공한 `OpenJDK21U-jre_x64_windows_hotspot_21.0.12.1_1.msi`를 실행하거나 설치된 Java 21 runtime을 사용한다.

PowerShell을 새로 열고 버전을 확인한다.

```powershell
java -version
```

수업에서 별도로 제공하는 폴더는 다음 파일을 포함한다.

```text
Jmol-classroom/
  Jmol.jar
  jmol.bat
  Open-water-HOMO.bat
  water-mo.mgf
```

`Jmol-classroom`은 현재 학생용 ZIP과 별도로 제공된다. `jmol.bat`과 `Open-water-HOMO.bat`는 수정하지 않고 사용한다. 제공된 `jmol.bat`은 자신의 폴더에 있는 `Jmol.jar`를 다음 실행문으로 연다.

```bat
java -Xmx512m -jar "%~dp0Jmol.jar" -J "set defaultLoadFilter ';'; if (_fileType == 'MopacGraphf'); load ''; endif;" %*
```

### 본인의 `.mgf`를 데스크톱 Jmol에서 열기

1. MOPAC 실습 폴더에서 본인이 생성한 `water-mo.mgf`를 찾는다.
2. `water-mo.mgf`를 별도로 제공된 `Jmol-classroom` 폴더에 복사하고 같은 이름의 기본 예제를 교체한다.
3. `Jmol-classroom`의 `Open-water-HOMO.bat`를 더블클릭한다.

`Open-water-HOMO.bat`는 같은 폴더의 `water-mo.mgf`를 `jmol.bat`에 전달하고 다음 Jmol 명령을 적용한다.

```text
mo HOMO
mo fill
mo nomesh
mo translucent 0.35
rotate y 65
rotate x 15
```

Jmol 창이 열리면 HOMO molecular orbital isosurface가 표시된다. 마우스로 분자를 드래그하면 회전한다.

Jmol의 **Console**에서 다음 명령으로 표시를 전환한다.

```text
mo LUMO
mo HOMO
```

화면에서 오른쪽 마우스 버튼을 누르고 다음 메뉴에서도 molecular orbital을 선택할 수 있다.

```text
Surfaces → Molecular Orbitals → 원하는 molecular orbital 선택
```

선택한 molecular orbital은 isosurface로 표시된다. 두 색은 molecular orbital의 서로 반대인 phase를 나타낸다.

## 8. Codex CLI로 시각화 계산 진행하기

Codex CLI에서 다음 요청을 그대로 사용할 수 있다.

```text
현재 폴더의 MOPAC 입력 파일을 확인하고 PM7 OPT GRAPHF 키워드로 계산해줘.
키워드를 임의로 만들거나 바꾸지 말고, 반드시 MOPAC 공식 키워드 목록
(https://openmopac.net/Manual/allkeys.html)과 대조해줘.
계산 후 JOB ENDED NORMALLY, FINAL HEAT OF FORMATION, .mgf 파일 생성 여부를 확인해줘.
생성한 water-mo.mgf를 별도로 제공된 Jmol-classroom 폴더의 기본 예제와 교체하고
Open-water-HOMO.bat를 더블클릭하는 단계까지 안내해줘.
```

`PM7`은 semiempirical Hamiltonian을 선택하고, `OPT`는 모든 원자 좌표의 geometry optimization flag를 활성화하며, `GRAPHF`는 데스크톱 Jmol에서 electronic structure와 molecular orbital을 표시할 `.mgf`를 만든다.

공식 참고 문서:

- [MOPAC 전체 키워드 목록](https://openmopac.net/Manual/allkeys.html)
- [Jmol 공식 웹사이트](https://jmol.sourceforge.net/)

## 실습 완료 체크

- [ ] `conda list mopac`에서 버전을 확인했다.
- [ ] `water.out`과 `water-mo.out`에서 정상 종료 및 최종 heat of formation을 확인했다.
- [ ] `PM7 OPT GRAPHF`로 `water-mo.mgf`를 생성했다.
- [ ] 본인의 `water-mo.mgf`를 별도 `Jmol-classroom` 폴더의 기본 예제와 교체했다.
- [ ] `Open-water-HOMO.bat`로 HOMO molecular orbital isosurface를 표시했다.
- [ ] Console 또는 `Surfaces → Molecular Orbitals` 메뉴에서 LUMO와 HOMO를 전환했다.
- [ ] 두 색이 molecular orbital의 서로 반대인 phase임을 설명할 수 있다.
