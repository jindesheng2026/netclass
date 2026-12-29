# -*- coding: utf-8 -*-
import sqlite3, os, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
# 板块标题残文词
titles=["巩固训练","巩固练习","巩固提高","举一反三","变式训练","能力提升","课后训练","强化训练","跟踪训练","拓展训练"]
rows=[]; n=0
for r in c.execute("SELECT id,resource_id,seq,qtype,stem,answer,analysis,has_answer,pickable,is_final,opts_bad FROM questions"):
    n+=1
    blob=(r['stem'] or '')+"\n"+(r['analysis'] or '')+"\n"+(r['answer'] or '')
    hit=[t for t in titles if t in blob]
    if not hit: continue
    # 仅当标题出现在 stem 末尾 20 字 或 analysis 末尾 20 字（板块标题串入题尾）
    tail_s=(r['stem'] or '')[-24:]; tail_a=(r['analysis'] or '')[-24:]
    tail=[t for t in hit if t in tail_s or t in tail_a]
    if not tail: continue
    inpool=int(r['pickable'] or 0)==1 and int(r['is_final'] or 0)==1 and int(r['opts_bad'] or 0)==0
    rows.append((r['id'],r['resource_id'],r['seq'],r['qtype'],r['has_answer'],r['pickable'],r['is_final'],int(inpool),"/".join(tail),(r['stem'] or '')[:60].replace("\n"," ")))
print("total",n,"尾部板块标题",len(rows),"在池",sum(x[7] for x in rows))
with open(r"data\export\_r88_scan_tail.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","rid","seq","qtype","ha","pk","fin","inpool","tail","stem"]); w.writerows(rows)
c.close()
