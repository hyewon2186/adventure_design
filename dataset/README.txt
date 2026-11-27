학습 데이터 폴더 (사진 파일은 용량·라이선스 때문에 저장소에서 제외)

C1_종이 / C2_플라스틱 / C3_비닐 / C4_캔고철 / C5_유리 / C6_음식물 / C7_일반 / 보류
splits/train.csv · val.csv · test.csv : 학습 70% · 검증 15% · 시험 15% 목록 (path, label)

사진 출처 (총 4,032장)
- TrashNet (MIT) https://github.com/garythung/trashnet : 종이(paper+cardboard), 플라스틱, 캔·고철(metal), 유리, 일반(trash)
- TACO https://github.com/pedropro/TACO : 표시된 비닐 영역만 잘라서 비닐(taco_crop) 894장
- RealWaste https://archive.ics.uci.edu/dataset/908/realwaste : 음식물(Food Organics) 411장
- 합성 이미지 200장(synthetic_bag) : 비닐, 학습용(train)에만 사용

다시 만들려면: 위 출처에서 사진을 받아 각 폴더에 넣고 python training/make_splits.py 실행
