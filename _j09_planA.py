# -*- coding: utf-8 -*-
"""D443 A 族：题干被切进选项首项 → 用源行重建"""
import json
import re
import sqlite3
import sys

sys.path.insert(0, r"E:\jin\netclass")
import textkit

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

IDS = (1742895, 1810224, 1811253, 1811387)
cache = {}
for qid in IDS:
    r = cur.execute('select id,stem,options,answer,images,resource_id,pickable from questions where id=?', (qid,)).fetchone()
    opts = json.loads(r['options'] or '[]')
    o0 = (opts[0] or '').strip()
    rid = r['resource_id']
    if rid not in cache:
        path = cur.execute('select path from resources where id=?', (rid,)).fetchone()[0]
        out = textkit.extract_text_lines(path, media_dir=None, prefix='x')
        cache[rid] = out[0] if isinstance(out, tuple) else out
    lines = cache[rid]
    key = re.sub(u'[ \\u3000]', '', o0)[:12]
    cand = None
    for i, l in enumerate(lines):
        if key and key in re.sub(u'[ \\u3000]', '', l):
            cand = i
            break
    print('=' * 60)
    print('#%s rid=%s pick=%s 源行=%s' % (qid, rid, r['pickable'], cand))
    if cand is None:
        print('   !! 源行定位失败')
        continue
    print('   源行原文: %r' % lines[cand][:140])
    # 选项行
    oline = None
    for j in range(cand + 1, min(len(lines), cand + 4)):
        l = lines[j]
        if re.search(u'[ABCD][．.、]', l) and u'．' in l or re.search(u'A[．.]', l):
            n = len(re.findall(u'[ABCD][．.、]', l))
            if n >= 3:
                oline = l
                break
    print('   选项行  : %r' % (oline[:120] if oline else None))
