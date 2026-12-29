# -*- coding: utf-8 -*-
"""核查 fig_orphan_fix10 的 clear_img 分支是否会误删必需图"""
import sqlite3, json, os, re
from PIL import Image

DB = r'E:\jin\netclass\data\app.db'
MEDIA = r'E:\jin\netclass\data\media'
STRONG = re.compile(r'(如\s*图|按\s*图|依\s*图|用\s*图|下\s*图|上\s*图|见\s*图|图\s*中|图\s*形'
                    r'|图\s*[0-9甲乙丙丁①②③④⑤⑥]|图\s*所示|示意图|统计图|坐标图|折线图|条形图|扇形图|图案|实物图)')


def is_junk(p):
    try:
        im = Image.open(p).convert('RGB')
    except Exception:
        return False
    w, h = im.size
    if not w or not h:
        return False
    sm = im.resize((80, 80))
    px = list(sm.getdata())
    dark = sum(1 for r, g, b in px if (r + g + b) / 3 < 235) / len(px)
    colored = sum(1 for r, g, b in px if max(r, g, b) - min(r, g, b) > 40) / len(px)
    return dark < 0.006 or (colored > 0.15 and h > w * 1.2)


con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
rows = con.execute("""SELECT q.id, q.resource_id, q.stem, q.images FROM quality_flags f
                      JOIN questions q ON q.id=f.qid
                      WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=0""").fetchall()
n_strong_alljunk = 0
samples = []
for qid, rid, stem, imgs in rows:
    if '【IMG' in (stem or '') or '【FIG' in (stem or ''):
        continue
    arr = json.loads(imgs or '[]')
    if not arr:
        continue
    junk = [a for a in arr if is_junk(os.path.join(MEDIA, str(rid), os.path.basename(a)))]
    if len(junk) == len(arr) and STRONG.search(stem or ''):
        n_strong_alljunk += 1
        if len(samples) < 10:
            samples.append((qid, rid, (stem or '')[:60].replace('\n', ' '), arr))
print('题干有强图指引却被判全垃圾:', n_strong_alljunk)
for s in samples:
    print(s)