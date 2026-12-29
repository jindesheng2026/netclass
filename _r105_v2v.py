# -*- coding: utf-8 -*-
import csv, os, sqlite3, collections
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')))
backfill={r['题目id'] for r in csv.DictReader(open(os.path.join(EXP,'_r105_B21回填候选_20261216.csv'),encoding='utf-8-sig'))}
con=sqlite3.connect(DB:=r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
pool={r['id'] for r in con.execute("""SELECT q.id FROM questions q JOIN resources r ON q.resource_id=r.id
    WHERE q.has_answer=1 AND q.pickable=1 AND q.is_final=1 AND COALESCE(q.opts_bad,0)=0 AND r.dup_of IS NULL""")}
qids=[r['题目id'] for r in rows]
print('清单',len(rows),' 去重后',len(set(qids)),' 已回填混入',len(set(qids)&backfill),' 非在池',len([q for q in qids if int(q) not in pool]))
print('桶合计',collections.Counter(r['桶'] for r in rows))
print('年级合计',collections.Counter(r['年级'] for r in rows))
# 抽验 B14 新增 / B21 回源
for b in ['B14','B21','B08']:
    rs=[r for r in rows if r['桶']==b][:3]
    for r in rs: print(f"\n[{b}] #{r['题目id']} {r['年级']} {r['处置动作']} 明细={r['明细']} 摘要={r['题干/摘要'][:30]}")
con.close()
