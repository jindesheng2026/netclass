# -*- coding: utf-8 -*-
"""step2: 把 _del_nonstem 的 181,930 题完整记录备份成 gzip jsonl"""
import sqlite3, json, gzip, os, time, sys

DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\backup\_del_nonstem_20261206.jsonl.gz"

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cols = [r[1] for r in con.execute("PRAGMA table_info(questions)")]
print("字段:", cols)

t0 = time.time()
n = 0
with gzip.open(OUT, 'wt', encoding='utf-8', compresslevel=6) as f:
    for row in con.execute("""
        SELECT %s FROM questions WHERE id IN (SELECT id FROM _del_nonstem)
        ORDER BY id""" % ','.join(cols)):
        f.write(json.dumps(dict(row), ensure_ascii=False) + '\n')
        n += 1
        if n % 20000 == 0:
            print("  %d 条 %.0fs" % (n, time.time() - t0), flush=True)
con.close()
sz = os.path.getsize(OUT) / 1024.0 / 1024.0
print("备份完成 %d 条 -> %s (%.1f MB) 用时 %.0fs" % (n, OUT, sz, time.time() - t0))

# 回读校验首尾
import itertools
with gzip.open(OUT, 'rt', encoding='utf-8') as f:
    first = json.loads(f.readline())
print("首条 #%s 卷%s" % (first['id'], first['resource_id']))
