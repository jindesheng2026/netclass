# -*- coding: utf-8 -*-
"""预生成公式卷标记：data/flag_formula/<rid> = '1'/'0'
只处理 media 里存在 png 且有同名 wmf 的卷（12,929 卷）。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from app import _wmf_text_only, _vol_formula

MEDIA = config.MEDIA_DIR
FLAG = os.path.join(config.DATA_DIR, 'flag_formula')
os.makedirs(FLAG, exist_ok=True)

done = skip = 0
for name in os.listdir(MEDIA):
    if not name.isdigit():
        continue
    rid = int(name)
    fp = os.path.join(FLAG, str(rid))
    if os.path.exists(fp):
        skip += 1
        continue
    d = os.path.join(MEDIA, name)
    try:
        fs = os.listdir(d)
    except Exception:
        continue
    wm = set(f[:-4].lower() for f in fs if f.lower().endswith('.wmf'))
    if not any(f.lower().endswith('.png') and f[:-4].lower() in wm for f in fs):
        continue
    v = _vol_formula(rid)
    with open(fp, 'w', encoding='utf-8') as f:
        f.write('1' if v else '0')
    done += 1
    if done % 500 == 0:
        print('done', done, 'skip', skip, flush=True)
print('FINISH done', done, 'skip', skip)
