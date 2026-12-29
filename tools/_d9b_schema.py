# -*- coding: utf-8 -*-
"""查库里是否另有「第64天/第65天/易错解答」内容；并看 questions 表 schema 与 #13578 images"""
import os, sys, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
for kw in ('第64天距离最值', '长方形美好邂逅', '易错解答之', '必刷60'):
    rows = cur.execute("SELECT id, resource_id, seq, length(stem) FROM questions WHERE stem LIKE ? LIMIT 6",
                       ('%' + kw + '%',)).fetchall()
    print(kw, '->', len(rows), rows)
print('\nPRAGMA table_info(questions):')
for r in cur.execute("PRAGMA table_info(questions)").fetchall():
    print('  ', r[1], r[2], 'notnull' if r[3] else '', 'default', r[4])
r = cur.execute("SELECT images FROM questions WHERE id=13578").fetchone()
im = r[0]
print('\n#13578 images 前 300 字:', (im or '')[:300], '  长度', len(im or ''))
print('images 解析为数组条数:', len(__import__('json').loads(im)) if im else 0)
con.close()
