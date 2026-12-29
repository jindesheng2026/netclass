# -*- coding: utf-8 -*-
import sys, os, sqlite3
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
for rid in (9330,29298,30989,5637,57288):
    rs=con.execute("SELECT id,qtype,stem,answer,analysis FROM questions WHERE resource_id=? AND pickable=1 ORDER BY id",(rid,)).fetchall()
    n=len(rs); ans=sum(1 for r in rs if nz(r['answer'])); anl=sum(1 for r in rs if len(nz(r['analysis']))>=30)
    meta=con.execute("SELECT name,is_answer_key,parse_status,answer_count,question_count FROM resources WHERE id=?",(rid,)).fetchone()
    print("\n=== rid=%d 在池=%d 有答案=%d 有解析=%d | key=%s status=%s | %s"%(rid,n,ans,anl,meta['is_answer_key'],meta['parse_status'],meta['name'][:34]))
    for r in rs[:8]:
        print("  #%d [%s] 答:%s 解:%s"%(r['id'],r['qtype'],nz(r['answer'])[:12],nz(r['analysis'])[:12]))
        print("      ",nz(r['stem'])[:50].replace("\n"," "))
con.close()
