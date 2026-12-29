# -*- coding: utf-8 -*-
"""实测解析前的学段闸：拿 3 卷 stage 空的 + 1 卷目录错的，看 _stage_gate 是否改对"""
import os, sys
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import db, ingest

for rid in (727735, 727736, 727737, 33852):
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r:
        print(rid, '不存在'); continue
    print('-', rid, '|', (r['name'] or '')[:46], '| 前:', r['stage'], r['grade'])
    r2 = ingest._stage_gate(r)
    print('  -> 后:', r2['stage'], r2['grade'])
