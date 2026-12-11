# 글꼴 시험판 (font-fix)

릴리스 전 시험용. 한글이 없는 Source Han Sans CN 글꼴(일반·굵게)을 Noto Sans KR(OFL)로 바꾸고,
喜鹊古字典 글꼴의 대체 글꼴을 SourceHanSerifSC로 지정해서 한글이 윈도 대체 글꼴로 흐리게 나오던 문제를 고침.

| 파일 | 원본 MD5 (xdelta 기준) | 적용 후 MD5 |
|---|---|---|
| ChristmasTina_Data/resources.assets | 44dc25d76b0f012e218042d155538072 (스팀 원본) | 33c95343a0178a67b667c972a21df991 |
| ChristmasTina_Data/sharedassets1.assets | 87c748a04fcbc75e06c24c4da3f72d2b (스팀 원본) | a572a5f9b25dadc280bdaac01ba49b50 |

resources.assets 결과물에는 v1.0.0의 UI 번역도 들어 있음.

| xdelta | MD5 |
|---|---|
| resources.assets.xdelta | 114dbeb5fea2fb1d8fb738942410218a |
| sharedassets1.assets.xdelta | edeb515a2590a63803a417440d4712af |

## 대사창 글자 해상도 (level1~4)

대사·메뉴 캔버스(Canvas-AdvUI, AdvSceneUI)는 월드 공간 캔버스라 글자를 1280x720 기준 크기로 그린 뒤 화면에 맞춰 늘림.
두 캔버스에 CanvasScaler(Dynamic Pixels Per Unit = 2)를 붙여 글자를 2배 해상도로 그리게 함.
다른 오브젝트는 그대로(바뀐 것: GameObject 2개의 컴포넌트 목록 + 새 CanvasScaler 2개).

| 파일 | 원본 MD5 | 적용 후 MD5 | xdelta MD5 |
|---|---|---|---|
| level1 | 93b473ff9189e238ed46eecb95397d48 | 31483c58f233dbc41b7777032220cd78 | 7520d109c10a0171ccd836b9e4835268 |
| level2 | 0a053dd8957973118089319d7e000687 | 19e341dfe8f7957ebdf13fcc6740bef9 | 05438755cc7d0b3586d3548ba349f4e2 |
| level3 | 4b1a4bc237ed13dd949416b0fa4bab60 | 8f462eb8620feb6b2dbae3fb0603f830 | 4e51144ecb55ab3da0a01b1ec77f92a7 |
| level4 | a290fff963039b42afa198397b8d34a1 | f784e131d83f08e1ea7c47a5e853614b | f8f6e37bf860bbd93f8057e60b247556 |
