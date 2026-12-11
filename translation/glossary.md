# Christmas Tina 번역 용어·말투 (영어판 기준)

## 이름
- Jing / Jing Xiaoran(景萧然) → 징 / 징샤오란. 별명 Michael (Jackson) → 마이클 (잭슨)
- Kanna / Sakurai Kanna(櫻井栞奈) → 칸나 / 사쿠라이 칸나
- Emi(絵美) → 에미. Emi가 칸나를 부를 때 Sis·Kanna 모두 "언니"
- Sakura (Shiori)(佐倉詩織, 부동산 회사 직원) → 사쿠라 씨 / 시오리
- Jiang / Jiang Xiaomo(江小墨, 사장) → 장 씨 / 장샤오모
- Tina → 티나(검은 고양이), Satou → 사토 씨(에미는 "사토 오빠"), Liu → 류, Minayo → 미나요, Kirishima → 기리시마
- Friends(징이 에미 이름으로 착각) → '친구'
- Japayuki → 자파유키, old station (building) → 옛 역사, timesheet → 근무표, waiting room → 대합실, night duty room → 숙직실
- seaweed bento → 김 도시락, pager → 삐삐, compensated dating → 원조교제, highway → 국도
- Bingpaile → 밍바이러, Zaoshang hao → 자오샹 하오, ni hao → 니하오

## 말투
- 지문: 1인칭 과거 "~했다". 칸나·징 시점이 장면마다 바뀜(음성 화자로 구분).
- 칸나 → 징: 반말(처음 만난 장면만 존댓말). 징 → 칸나·에미: 반말.
- 칸나 → 사쿠라 씨·어른: 해요체. 사쿠라 씨 → 칸나·징: 친근한 반말.
- 징 → 장 씨: 퉁명스러운 해요체. 장 씨 → 징: 반말.
- 에미 → 칸나: 반말, 에미 → 징: "징 오빠" + 해요체.
- 말줄임표는 …, 따옴표는 원문처럼 곧은 따옴표 "…" 유지. 줄 앞 `\n`·앞 공백·줄 수는 원문과 똑같이.

## 파일
- ko/chNN.tsv: "줄번호<TAB>번역". 줄번호는 tools/dump.py가 보여 주는 책별 순번.
- tools/check.py NN 으로 검사.

## 추가 (09~)
- platform → 플랫폼, tracks/rails → 선로, wok → 중화 냄비, tracksuit → 체육복, crutches → 목발
- Haizi(孩子) → 하이즈, Golden Week → 골든위크, pumpkin seeds → 호박씨, sunflower seeds → 해바라기씨
- 칸나 지문에서 징 = "그" / "그 남자", 징 지문에서 칸나 = "그 애"(이름을 부르기 전까지), 에미 = "아이"/"에미"
- 징 → 사쿠라 씨: 해요체. 거리의 여자애들 → 사쿠라: "시오리 씨"
- 원문 따옴표 오타를 고친 줄은 ko/exceptions.txt 에 적음

## 추가 (15~34)
- sidewalk cafe → 노천카페, shumai → 슈마이, meat bun → 고기만두, dim sum/yum cha → 딤섬, apricot jelly → 행인두부
- safe → 금고, public bath → 센토, hot spring → 온천, tupperware → 반찬통, karaoke → 가라오케(노래방 X)
- Meiji Shrine → 메이지 신궁, Takeshita Street → 다케시타 거리, Yoyogi → 요요기, Shizunami → 시즈나미, Guangzhou → 광저우
- Bon → 오봉, Ancestor's Day → 청명절, Down to the Countryside Movement → 상산하향 운동, Cultural Revolution → 문화 대혁명
- Iori → 이오리(사쿠라 이오리), Lin → 린(하게체, "자네"), Akemi → 아케미 씨, Erena → 에레나 씨
- hostess club → 호스티스 클럽, kickbacks → 상납금, pay(장 씨가 주는 돈) → 품삯, "fine/all right" → 괜찮다
- 장 씨 → 칸나: 하게체("자네… 하게"), 장 씨 → 징·시오리: 반말, 시오리 → 장 씨: 반말("당신", "영감")
- 징의 아버지: 해라체("공부해야 한다"), 의사: 합쇼/해요체
- 34장(가라오케 덤 이야기): Google → 구글, Shouwa/Heisei → 쇼와/헤이세이, Jay Chou 'Fine Day' → 주걸륜 '청천', Teresa Teng → 등려군

## UI 글 (ko_ui/ui.tsv)
- 챕터 제목은 "ChapterNN：" 머리는 그대로 두고 뒤만 번역. 영어판 제목이 일본어 원제와 뜻이 다른 것(03 猜疑, 09 戸惑, 14 心雨, 16 翌檜, 19 客愁, 24 墨跡, 29 涙跡 등)은 같은 파일에 들어 있는 일본어 원제를 보고 옮김.
- 음악 제목은 원래 영어인 곡은 그대로, 한자 제목인 곡만 번역. 가사는 건드리지 않음.

## 빌드
- python3 -I tools/build.py <원본 ChristmasTina_Data> <출력 폴더> → script 번들 + resources.assets
- 원본 MD5: script ede4c84a7d84a7daebd5c23a54a80a76 / resources.assets 44dc25d76b0f012e218042d155538072
- 패치 후 MD5: script 8e423fcdf454067b681fb377f8ca9672 / resources.assets ad739eca4a6cdf4cf3b721aa4b6c7a30 (2026-12-11 빌드)
- resources.assets 는 93MB라 build/patch/resources.assets.xdelta (4KB)로 배포: xdelta3 -d -s 원본 patch.xdelta 새파일

## 그림 글자 (2026-12-11)
- 만드는 법: img/tools 의 g_*.py 로 새 PNG(img/new) → patch.py 가 원본 .resS·image 번들에 제자리로 넣음(크기·형식 유지) → verify.py. 글꼴 Noto Serif/Sans KR(OFL).
- 결과물 build/patch2: sharedassets4.assets.resS(통째), image.xdelta, resources.assets.resS.xdelta, resources.assets.xdelta (모두 원본 기준).
- 19장 제목은 그림 칸이 좁아 "여수"로 함(ui.tsv도 같음).
- 메뉴 표현: 여행 시작 / 기억 떠올리기 / 짐 정리 / 특전 / 여행 마치기 / 챕터 선택, 저장(기억에 새기기), 타이틀(다른 여행).
