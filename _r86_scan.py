# -*- coding: utf-8 -*-
import sqlite3, os, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
img=re.compile(r"【IMG:[^】]*】|img[^>]*>",re.I)
rows=[]; inpool=0
for r in c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,q.analysis,q.has_answer,q.pickable,q.is_final,r.dup_of,q.opts_bad
 FROM questions q LEFT JOIN resources r ON q.resource_id=r.id"""):
    stem_txt=img.sub("",r['stem'] or "").strip()
    ans_img=bool(re.search(r"【IMG:",r['answer'] or ""))
    ana_empty=(r['analysis'] or "").strip()==""
    if stem_txt=="" and ans_img and ana_empty:
        flag=(r['has_answer']==1 and r['pickable']==1 and r['is_final']==1 and r['dup_of'] is None and (r['opts_bad'] or 0)==0)
        rows.append({"id":r['id'],"rid":r['resource_id'],"seq":r['seq'],"qtype":r['qtype'],
                     "inpool":1 if flag else 0,"answer":(r['answer'] or "")[:60],
                     "stem":(r['stem'] or "")[:60]})
        if flag: inpool+=1
print("candidates",len(rows),"inpool",inpool)
out=r"data\export\整题公式图答案图解析空候选_20261216.csv"
with open(out,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["id","rid","seq","qtype","inpool","answer","stem"])
    w.writeheader(); w.writerows(rows)
c.close()
