# -*- coding: utf-8 -*-
"""抽查 835 批的 ok(fullnum) 与 miss"""
import sqlite3, os, sys, csv
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import origmatch as om

con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
rows = list(csv.DictReader(open(r'E:\jin\netclass\data\export\orig_recheck2_20261214_0957.csv', encoding='utf-8-sig')))
cache = {}


def load(rid):
    if rid not in cache:
        rr = con.execute("SELECT path,subject,name FROM resources WHERE id=?", (rid,)).fetchone()
        subsup = any(k in (rr['subject'] or '') for k in ('化学', '科学', '物理'))
        cache[rid] = (om.load_blocks(rr['path'], subsup=subsup), rr['name'])
    return cache[rid]


print('===== ok(fullnum) 抽样')
for r in [x for x in rows if x['判定'] == 'ok' and x['依据'] == 'fullnum'][:6]:
    rid = int(r['卷id'])
    (blocks, full), name = load(rid)
    stem = om.norm(r['stem前80'])
    nr = om.num_runs(stem)
    hits = [t for t in nr if t in full]
    print('--- #%s seq%s 数字串%d个命中%d' % (r['题id'], r['题序'], len(nr), len(hits)))
    print('   题:', r['stem前80'][:60])
    print('   串:', nr[:5])
    if hits:
        p = full.find(hits[0])
        print('   卷:', full[max(0, p - 20):p + 60])

print('===== miss 抽样（看卷结构）')
for r in [x for x in rows if x['判定'] == 'miss'][:4]:
    rid = int(r['卷id'])
    (blocks, full), name = load(rid)
    seqs = [x['seq'] for x in con.execute("SELECT seq FROM questions WHERE resource_id=? ORDER BY seq", (rid,))]
    print('--- #%s 卷%s seq%s %s | %s' % (r['题id'], rid, r['题序'], r['说明'], (name or '')[:26]))
    print('   卷面题号%2d个: %s' % (len(blocks), sorted(blocks)[:16]))
    print('   题库 %2d 题: seq %s..%s' % (len(seqs), seqs[:5], seqs[-3:]))
    print('   题:', r['stem前80'][:70])