# -*- coding: utf-8 -*-
r"""stage1_look.py —— 看 53640 与零散「解：」题的真实形态"""
import sqlite3, re

DB = r'E:\jin\netclass\data\app.db'
RE_SOLVE = re.compile(r'^\s*(解|求证|证明|答)\s*[:：]')
c = sqlite3.connect(DB)

print('=== 卷 53640 ===')
for r in c.execute("select id, seq, qtype, substr(stem,1,150), substr(answer,1,30), "
                   "substr(analysis,1,60), pickable from questions where resource_id=53640 order by seq"):
    print(r)

print('\n=== 卷 53642 前 3 题 ===')
for r in c.execute("select id, seq, qtype, substr(stem,1,120), substr(answer,1,20), pickable "
                   "from questions where resource_id=53642 order by seq limit 3"):
    print(r)

print('\n=== 零散「解：」样本（非上述卷，随机 12 条）===')
rows = []
for qid, rid, seq, qt, stem, ans, ana in c.execute(
        "select id, resource_id, seq, qtype, stem, answer, analysis from questions "
        "where pickable=1 and resource_id not in (53642,53640,16137,17140,17897,27580,1347,17735,17767,47239,17689,17981,40539)"):
    if stem and RE_SOLVE.match(stem):
        rows.append((qid, rid, seq, qt, stem, ans, ana))
print('零散总数 %d' % len(rows))
for qid, rid, seq, qt, stem, ans, ana in rows[:12]:
    print('\n#%d 卷%d seq%d %s' % (qid, rid, seq, qt))
    print('  stem: %s' % (stem or '')[:170].replace('\n', ' '))
    print('  ans : %s' % (ans or '')[:60].replace('\n', ' '))
    print('  ana : %s' % (ana or '')[:100].replace('\n', ' '))
c.close()
