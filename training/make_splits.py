"""
학습/검증/시험 데이터 나누기 (2026-11-09)
- dataset/ 아래 7대 분류 폴더(C1~C7)의 사진을 분류별로 70% / 15% / 15% 로 나눕니다.
- 사진은 옮기지 않고, 목록 파일(dataset/splits/train.csv · val.csv · test.csv)만 만듭니다.
- 합성 이미지(synthetic_bag)는 실제 사진이 아니므로 학습(train)에만 넣습니다.
- 같은 결과가 나오도록 seed=42 로 고정합니다.
사용법: 프로젝트 폴더에서  python training/make_splits.py
"""
import csv, os, random
from collections import Counter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dataset')
CLASSES = ['C1_종이', 'C2_플라스틱', 'C3_비닐', 'C4_캔고철', 'C5_유리', 'C6_음식물', 'C7_일반']
TRAIN_ONLY = {'synthetic_bag'}
EXT = ('.jpg', '.jpeg', '.png')
random.seed(42)

rows = {'train': [], 'val': [], 'test': []}
for label, cls in enumerate(CLASSES):
    real, synth = [], []
    for dp, _, fs in os.walk(os.path.join(ROOT, cls)):
        for f in sorted(fs):
            if f.lower().endswith(EXT):
                rel = os.path.relpath(os.path.join(dp, f), ROOT).replace('\\', '/')
                (synth if os.path.basename(dp) in TRAIN_ONLY else real).append(rel)
    random.shuffle(real)
    n = len(real); nv = round(n * 0.15); nt = round(n * 0.15)
    parts = {'test': real[:nt], 'val': real[nt:nt + nv], 'train': real[nt + nv:] + synth}
    for k, v in parts.items():
        rows[k] += [(p, label, cls) for p in v]

os.makedirs(os.path.join(ROOT, 'splits'), exist_ok=True)
for k, v in rows.items():
    with open(os.path.join(ROOT, 'splits', k + '.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['path', 'label', 'class']); w.writerows(v)
    c = Counter(r[2] for r in v)
    print(f'{k:5s} {len(v):5d}장 ', ' · '.join(f'{x[:2]} {c[x]}' for x in CLASSES))
