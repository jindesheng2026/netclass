# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,qtype,sub,stem,options,answer,analysis,has_answer,images,points FROM questions WHERE txt_reason=? ORDER BY id""",('统一质检 S06：同卷长答案塌缩',)).fetchall()
print("命中",len(rows))
print("题型",collections.Counter(r[3-1] if False else r[2] for r in rows))
print("ha",collections.Counter(r[8] for r in rows))
print("sub",collections.Counter(r[3] for r in rows))
def alen(a): return len((a or '').strip())
import statistics
al=[alen(r[6]) for r in rows]
print("答案长度 中位",statistics.median(al),"min",min(al),"max",max(al),"=0",sum(1 for x in al if x==0),"<=3",sum(1 for x in al if x<=3))
print("解析空",sum(1 for r in rows if not (r[7] and r[7].strip())))
for r in rows[:12]:
    print("="*70)
    print(f"#{r[0]} rid={r[1]} {r[2]}/{r[3]} ans_len={alen(r[6])} ha={r[8]} imgs={r[9]}")
    print(" STEM:",(r[4] or '')[:80].replace('\n','|'))
    print(" ANS :",repr(r[6])[:160])
    print(" ANA :",(r[7] or '')[:70].replace('\n','|'))
db.close()
