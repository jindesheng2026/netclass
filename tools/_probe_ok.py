# -*- coding: utf-8 -*-
"""抽查 ok(full/fullnum) 的题：看命中位置上下文是否真是同一题"""
import sqlite3, os, sys, csv
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import origmatch as om

con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
rows = list(csv.DictReader(open(r'E:\jin\netclass\data\export\orig_recheck2_20261214_0954.csv', encoding='utf-8-sig')))
pick = [r for r in rows if r['判定'] == 'ok' and r['依据'] in ('full', 'fullnum')][:8]
cache = {}
for r in pick:
    rid = int(r['卷id'])
    if rid not in cache:
        rr = con.execute("SELECT path,subject FROM resources WHERE id=?", (rid,)).fetchone()
        subsup = any(k in (rr['subject'] or '') for k in ('化学', '科学', '物理'))
        cache[rid] = om.load_blocks(rr['path'], subsup=subsup)
    blocks, full = cache[rid]
    stem = om.norm(r['stem前80'])
    pos = full.find(stem[:20]) if stem else -1
    print('--- #%s 卷%s %s' % (r['题id'], rid, r['依据']))
    print('   题:', r['stem前80'][:70])
    print('   卷:', full[max(0, pos - 30):pos + 90] if pos >= 0 else '(前20字未直接命中，靠片段)')