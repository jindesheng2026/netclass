# -*- coding: utf-8 -*-
"""D444 扫描：数字中间夹的黑点小图（疑似小数点）"""
import os
import re
import sqlite3

from PIL import Image

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')
GAP = re.compile(u'([0-9])[ \\u3000]*【IMG:([^】]*)】[ \\u3000]*([0-9])')
MEDIA = r'E:\jin\netclass\data\media'

rows = cur.execute("select id,stem,resource_id,pickable from questions where stem like '%【IMG:%'").fetchall()
cand = []
for r in rows:
    for m in GAP.finditer(r['stem'] or ''):
        name = m.group(2)
        p = os.path.join(MEDIA, str(r['resource_id']), name)
        if not os.path.exists(p):
            cand.append((r['id'], name, 'MISSING', r['pickable'], m.group(0)))
            continue
        try:
            im = Image.open(p).convert('RGB')
        except Exception:
            continue
        w, h = im.size
        px = list(im.getdata())
        dark = sum(1 for c in px if sum(c) < 240)
        ink = dark / max(1, len(px))
        ar = w / max(1, h)
        if w <= 30 and h <= 30 and ink >= 0.85 and 0.6 <= ar <= 1.6:
            cand.append((r['id'], name, '%dx%d ink=%.2f' % (w, h, ink), r['pickable'], m.group(0)))
print('黑点小图夹数字', len(cand), '处，涉及题', len(set(c[0] for c in cand)), '在池', len(set(c[0] for c in cand if c[3] == 1)))
for c in cand[:12]:
    print('  #%s %s %s | %r' % (c[0], c[1], c[2], c[4]))
con.close()
