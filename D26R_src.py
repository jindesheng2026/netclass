# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT q.id,q.resource_id,q.images,q.qtype,q.has_answer,r.path,r.ext,r.parse_status,r.question_count,r.answer_count,r.quality FROM questions q JOIN resources r ON q.resource_id=r.id WHERE q.txt_reason LIKE '%破图%' ORDER BY q.id""").fetchall()
print("题数",len(rows))
ext=collections.Counter(r[6] for r in rows)
print("源卷ext",ext)
# 按 rid 聚合
byrid=collections.defaultdict(list)
for r in rows: byrid[r[1]].append(r)
print("rid 卷数",len(byrid))
miss=[]
for rid,rs in byrid.items():
    p=rs[0][5]
    ok=os.path.exists(p) if p else False
    if not ok: miss.append((rid,rs[0][6],p))
print("源卷不可达",len(miss))
for m in miss[:20]: print(" MISS",m[0],m[1],str(m[2])[:70])
# 可达卷 ext 分布
okext=collections.Counter(rs[0][6] for rid,rs in byrid.items() if os.path.exists(rs[0][5] or ''))
print("可达卷ext",okext)
db.close()
