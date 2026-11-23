# AI유기합성학: MOPAC 실습

1. [설치 및 실행 가이드](mopac-installation-guide.md)를 먼저 읽는다. Windows Intel/AMD 64비트 PC용 안내이다.
2. Miniforge와 MOPAC 환경을 준비한다. 다운로드는 수업 전에 완료한다.
3. 가이드의 실습 폴더에 `water.mop`와 `water-mo.mop`를 복사하거나 가이드의 코드로 생성한다.
4. 물 분자의 PM7 geometry optimization 계산이 정상 종료되는지 확인한다.
5. `PM7 OPT GRAPHF`로 본인의 `water-mo.mgf`를 생성한다.
6. 별도로 제공된 `Jmol-classroom` 폴더에 `water-mo.mgf`를 복사하여 기본 예제를 교체하고 `Open-water-HOMO.bat`를 더블클릭한다.
7. 데스크톱 Jmol에서 HOMO 또는 LUMO molecular orbital isosurface를 표시하고 두 색의 phase를 확인한다.

성공 기준: `.out`의 정상 종료 문구와 최종 heat of formation, `.mgf` 생성, 데스크톱 Jmol의 molecular orbital isosurface 표시를 모두 확인한다.

설치 중 함께 보는 소개 슬라이드: [PowerPoint](MOPAC-introduction-slides.pptx) · [PDF](MOPAC-introduction-slides.pdf). Codex CLI는 선택 사항이다.

파일을 열 때 한글이 깨지면 편집기의 인코딩을 UTF-8로 설정한다. ZIP 파일은 먼저 압축을 풀고 사용한다.

검증된 결과의 참고 화면: [HOMO](reference/water-homo.png), [LUMO](reference/water-lumo.png). 본인의 화면과 모양을 비교하되 마우스 회전에 따라 보이는 방향은 다를 수 있다.

데스크톱 Jmol 실행 파일과 launcher가 든 `Jmol-classroom` 폴더는 현재 학생용 ZIP과 별도로 제공된다. 설치 가이드에 따라 Java 21 runtime을 준비한다.
