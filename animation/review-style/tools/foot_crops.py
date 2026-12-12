"""Watchman M1_2 / M1_3 foot crops, f16-24, pass 02 (review-after-02) vs pass 03 (review-after-03).
Run: blender -b animation/blend/WatchmanMedium.blend --python animation/review-after-03/tools/foot_crops.py
"""
import sys, csv
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from capture import *

FRAMES = ['16', '17', '18', '19', '20', '21', '21.42', '22', '23', '24']
rows = []
for clip in ('M1_2', 'M1_3'):
    for tag, folder in (('02', review.parent / 'review-after-02'), ('03', review)):
        cap = folder / 'capture' / 'WatchmanMedium' / clip
        index = {r['frame']: r['file'] for r in csv.DictReader((cap / 'frames.csv').open())}
        tiles = []
        for f in FRAMES:
            img = pixels(cap / index[f])[:256]
            crop = img[120:248, 56:200]           # legs and feet
            tile = np.zeros((128 + 22, 144, 3), dtype=np.float32)
            tile[:128] = crop
            label = '%s %s f%s' % (tag, clip, f)
            for col, char in enumerate(label[:14]):
                left = (ord(char) - 32) * 10
                tile[129:149, 2 + 10 * col:12 + 10 * col] = atlas[:, left:left + 10]
            tiles.append(tile)
        rows.append(np.concatenate(tiles, axis=1))
out = review / 'watchman-m1_2-m1_3-feet-f16-24.png'
save_image(out, np.concatenate(rows, axis=0))
print('WROTE', out)
