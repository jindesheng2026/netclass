# -*- coding: utf-8 -*-
"""勘查 miss 卷：卷面题号 vs 题库 seq"""
import sqlite3, os, sys, csv
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import origmatch as om

con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
rows = list(csv.DictReader(open(r'E:\jin\netclass\data\export\orig_recheck2_20261214_0953.csv', encoding='utf-8-sig')))
miss = [r for r in rows if r['判定'] == 'miss']
print('miss', len(miss))
seen = set()
shown = 0
for r in miss:
    rid = int(r['卷id'])
    if rid in seen or shown >= 4:
        continue
    seen.add(rid); shown += 1
    rr = con.execute("SELECT path,subject,name FROM resources WHERE id=?", (rid,)).fetchone()
    subsup = any(k in (rr['subject'] or '') for k in ('化学', '科学', '物理'))
    blocks, full = om.load_blocks(rr['path'], subsup=subsup)
    seqs = [x['seq'] for x in con.execute("SELECT seq FROM questions WHERE resource_id=? ORDER BY seq", (rid,))]
    print('=== 卷%d %s' % (rid, (rr['name'] or '')[:34]))
    print('   卷面题号:', sorted(blocks)[:40])
    print('   题库 seq :', seqs[:40])
    print('   本题:', r['题id'], 'seq', r['题序'], r['说明'], '|', r['stem前80'][:60])