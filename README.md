# Christmas Tina -泡沫冬景- 비공식 한국어 패치 v1.0.1

개인이 만든 무료·비영리 팬 한국어 패치입니다.
원작사 NEKODAY WORKS와 공식 배포처가 제작하거나 승인한 공식 제품이 아닙니다.
게임 및 원작 관련 권리는 해당 권리자에게 있습니다.

> 게임 본편이 필요합니다. Steam에서 정품을 구매해 주세요.

## 원작 게임

1987년 일본을 무대로, 중국에서 건너온 징샤오란과 사쿠라이 칸나, 그리고 검은 고양이 티나가 엮어 가는 이야기를 그린 비주얼 노벨입니다.

- Steam: https://store.steampowered.com/app/1049100/

## 번역 범위

Steam판의 **영어판**을 바탕으로 옮겼습니다.

- 본편 대사 전체: 프롤로그~31장(18.5장·30.5장 포함), 9,273줄
- UI 글: 챕터 제목, 확인 창, 음악 감상실의 곡 제목·설명
- 한글로 다시 그린 그림 253장
  - 타이틀 메뉴(평소·마우스 올렸을 때), 게임 안 메뉴, 저장·불러오기·백로그·특전 화면 버튼
  - 설정 화면(기본·소리 탭, 모든 선택 버튼), 예/아니요 확인 창
  - 챕터 선택 화면의 챕터 이름·설명, 챕터 로딩 화면 제목
  - 장면 그림: 날짜·장소 자막, 오프닝 자막, 스태프 역할 이름, 연출용 글자
  - 첫 실행 도움말
- 한글 글꼴: 한글이 없던 고딕체 글꼴을 Noto Sans KR로 바꿔 한글이 Windows 대체 글꼴로 흐리게 나오던 문제를 고침

## 번역 방식

이 패치의 번역은 AI(Claude)로 만든 뒤, 전체를 한 번 더 다듬고 게임 화면에서 확인했습니다.
어색하거나 틀린 문장이 있으면 Issues로 알려 주세요.

## 지원 환경

- Steam판 (Windows), 게임 빌드 2021-12-14 (2026년 12월 기준 최신)
- Steam 게임 언어가 **영어**일 때 쓰는 파일에 적용됩니다. 게임 안 언어 설정도 English로 두세요.
- 게임이 업데이트되면 패치가 맞지 않을 수 있습니다. 적용 프로그램이 원본 파일을 확인한 뒤에만 적용합니다.

## 설치

1. [Releases](https://github.com/mobicsoka4902/christmas-tina-ko/releases/latest)에서 `ChristmasTina_ko_v1.0.1.zip`을 받습니다. (저장소의 [`release/ChristmasTina_ko_v1.0.1.zip`](release/ChristmasTina_ko_v1.0.1.zip)과 같은 파일)
2. 압축을 게임 폴더에 풉니다.
   - 게임 폴더: Steam 라이브러리에서 게임 우클릭 → 관리 → 로컬 파일 보기
   - 보통 `C:\Program Files (x86)\Steam\steamapps\common\Christmas Tina`
3. 게임을 끈 상태에서 게임 폴더에 생긴 `한글패치_적용.bat`을 실행합니다.
   - 바뀌는 파일 11개를 하나씩 원본인지 확인하고 적용합니다. 큰 파일(360MB)이 있어 1~2분쯤 걸립니다.
4. 게임을 켜면 바로 한국어로 나옵니다. 세이브 데이터는 그대로 쓸 수 있습니다.

**v1.0.0에서 올리는 경우**: 먼저 Steam에서 "게임 파일 무결성 확인"으로 원본을 되돌린 뒤 새 압축을 풀고 `한글패치_적용.bat`을 실행해 주세요. (안 하면 "이전 버전 한글패치가 적용된 파일입니다"라고 나옵니다.)

"원본 파일과 다릅니다"라고 나오면 Steam에서 게임 우클릭 → 속성 → 설치된 파일 → "게임 파일 무결성 확인"을 한 뒤 다시 실행해 주세요.

### 삭제

Steam에서 "게임 파일 무결성 확인"을 하면 원래대로 돌아갑니다.

### 주의

- Steam에서 무결성 확인을 하거나 게임이 업데이트되면 영어 원본으로 돌아갑니다. 그때는 `한글패치_적용.bat`을 다시 실행해 주세요.

## 패치 방식

게임 데이터 전체를 배포하지 않고, 원본과 바뀐 부분의 차이(xdelta)만 담았습니다. 그림은 크기와 형식을 그대로 두고 픽셀만 바꿨습니다.

| 파일 | 내용 |
|---|---|
| `korean_patch/delta/script.xdelta` | 대사 (`StreamingAssets\Windows\script`) |
| `korean_patch/delta/resources.assets.xdelta` | UI 글, 고딕체 글꼴 교체 |
| `korean_patch/delta/sharedassets1.assets.xdelta` | 굵은 고딕체 글꼴 교체 |
| `korean_patch/delta/level1~4.xdelta` | UI 캔버스 2개에 CanvasScaler 추가(메뉴·설정 등 일반 글자를 2배 해상도로 그림) |
| `korean_patch/delta/resources.assets.resS.xdelta` | 챕터 선택 화면 설명 그림 |
| `korean_patch/delta/sharedassets1.assets.resS.xdelta`, `sharedassets4.assets.resS.xdelta` | 메뉴·설정·버튼 그림 |
| `korean_patch/delta/image.xdelta` | 장면 그림 (`StreamingAssets\Windows\image`) |
| `korean_patch/files.txt` | 파일별 원본·적용 후 MD5 |
| `korean_patch/xdelta3.exe` | xdelta 3.1.0 (GPL v2, `xdelta3_README.txt` 참고) |

## 알려진 문제·번역하지 않은 부분

- 영어로 둔 그림 글자: 화면 위 큰 장식 글자(System, Menu, Save Data, Gallery 등), 설정 화면의 BASIC·SOUND, 0%·100%, 화면 아래 작은 퀵 버튼 라벨(AUTO, SKIP 등), 챕터 선택 화면의 연도 제목(1987' SUMMER 등). 장식으로 쓰인 글자라 그대로 두었습니다.
- 스태프 이름, 제작사 로고, 중국어·일본어로 된 큰 오프닝 글자, 한 글자씩 나오는 중국어 연출 글자는 원본 그대로입니다.
- DLC(사이드 스토리)는 번역하지 않았습니다.
- 대사창 글자는 게임 엔진이 1280x720 기준 크기로 그린 뒤 화면에 맞춰 늘리기 때문에, 고해상도 화면에서는 조금 부드럽게 보입니다(원작 영어판도 같음).
- 19장 제목은 로딩 화면 칸이 좁아 "여수(旅愁)"로 줄였습니다.

## 글꼴

- 그림 글자: Noto Serif KR, Noto Sans KR (SIL Open Font License)
- 게임 글꼴: Noto Sans KR Regular·Bold (SIL Open Font License 1.1, [`OFL.txt`](OFL.txt)). 게임 안 Source Han Sans CN 글꼴 자리에 넣었고, 줄 간격 값만 원래 글꼴에 맞춰 바꿨습니다(만드는 방법은 `translation/tools/font/`).

## 폴더 구성

| 폴더 | 내용 |
|---|---|
| `release/` | 설치용 압축 (적용 bat + korean_patch) |
| `korean_patch/`, `한글패치_적용.bat` | 압축과 같은 내용 |
| `translation/` | 번역문(`ko/`, 한국어만, `ui.tsv`는 UI 글), 용어집(`glossary.md`), 한글 그림(`img_ko/`), 빌드 도구(`tools/`) |

## 패치 파일 정보

- `ChristmasTina_ko_v1.0.1.zip` — 16,646,603 bytes, CRC32 `979A519F`, MD5 `cae6650f97472e4e331a5478c3ea1c2e`

## 변경 기록

- v1.0.1 — 한글이 흐리게 나오던 문제 수정: 한글이 없던 고딕체 글꼴(Source Han Sans CN)을 Noto Sans KR로 교체, 장식 글꼴의 대체 글꼴을 본문 명조체로 지정, 메뉴·설정 등 일반 UI 글자를 2배 해상도로 그리게 함. 바뀌는 파일 6개 → 11개.
- v1.0.0 — 첫 공개판
