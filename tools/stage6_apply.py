# -*- coding: utf-8 -*-
r"""stage6_apply.py —— 剔除「证明：∵…∴…」型题干（保留求证类正常题干）
用法: python tools\stage6_apply.py [--apply]
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
APPLY = '--apply' in sys.argv
OUT = r'E:\jin\netclass\data\export\证明题干剔除_20261205.csv'
RE_PROOF = re.compile(r'^\s*(证明|解)\s*[:：]')

c = sqlite3.connect(DB)
BLOCKED = {rid for (rid,) in c.execute("select rid from pool_block where coalesce(active,1)=1")}
kill = []
for qid, rid, seq, qt, stem in c.execute(
        "select id, resource_id, seq, qtype, stem from questions where pickable=1"):
    if rid in BLOCKED or not stem or not RE_PROOF.match(stem):
        continue
    if '∵' in stem or '∴' in stem:
        kill.append((qid, rid, seq, qt, stem[:80].replace('\n', ' ')))

print('剔除 %d 题（题干是证明过程）' % len(kill))
for r in kill[:10]:
    print(('  #%d 卷%d seq%d | ' % r[:3]) + r[4][:70])
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '题型', '题干头'])
    w.writerows(kill)
print('清单:', OUT)
if APPLY:
    c.executemany("update questions set pickable=0 where id=?", [(r[0],) for r in kill])
    c.commit()
    print('已剔除，池内剩余 %d 题' % c.execute("select count(*) from questions where pickable=1").fetchone()[0])
else:
    print('[dry run] 加 --apply 执行')
c.close()
