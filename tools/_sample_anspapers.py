# -*- coding: utf-8 -*-
"""抽 4 卷核对 v8 命中是否真是「纯答案卷」"""
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
for rid in (2312, 5762, 8676, 731115, 732774):
    r = con.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()
    print('\n===== 卷 %s %s =====' % (rid, r['name'][:60]))
    for q in con.execute('SELECT id, seq, qtype, stem, answer FROM questions WHERE resource_id=? ORDER BY seq LIMIT 6', (rid,)):
        print(' #%s [%s] 题干: %s | 答案: %s' % (
            q['id'], q['qtype'], (q['stem'] or '')[:55].replace('\n', ' '), (q['answer'] or '')[:40].replace('\n', ' ')))
