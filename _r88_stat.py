# -*- coding: utf-8 -*-
import sqlite3, os, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
tot=c.execute("SELECT COUNT(*) n FROM questions").fetchone()['n']
bad=c.execute("SELECT COUNT(*) n FROM questions WHERE COALESCE(opts_bad,0)<>0").fetchone()['n']
print("total",tot,"opts_bad",bad)

titles=["巩固训练","巩固练习","巩固提高","强化训练","课后训练","拓展训练","跟踪训练","能力提升","变式训练"]
tight=[]; wide=[]
for r in c.execute("SELECT id,resource_id,seq,qtype,stem,answer,analysis,has_answer,pickable,is_final,opts_bad FROM questions"):
    blob=(r['stem'] or '')+"\n"+(r['analysis'] or '')+"\n"+(r['answer'] or '')
    hit=[t for t in titles if t in blob]
    if not hit: continue
    inpool=int(r['pickable'] or 0)==1 and int(r['is_final'] or 0)==1 and int(r['opts_bad'] or 0)==0
    tail_s=(r['stem'] or '')[-24:]; tail_a=(r['analysis'] or '')[-24:]
    tail=[t for t in hit if t in tail_s or t in tail_a]
    if not tail: continue
    wide.append((r['id'],r['resource_id'],r['seq'],r['qtype'],r['has_answer'],r['pickable'],r['is_final'],int(inpool),"/".join(tail),(r['stem'] or '')[:70].replace("\n"," ")))
    # 收紧：标题独占末行（长度<=14）
    ok=False; last=""
    for txt in ((r['stem'] or ''),(r['analysis'] or '')):
        if not txt: continue
        ln=[x.strip() for x in txt.split("\n") if x.strip()]
        if ln:
            last=ln[-1]
            if any(t in last for t in titles) and len(last)<=14 and re.fullmatch(r'[^\d．。]{2,10}[\sA-Za-z0-9．.]*', last):
                ok=True; break
    if ok:
        tight.append((r['id'],r['resource_id'],r['seq'],r['qtype'],r['has_answer'],r['pickable'],r['is_final'],int(inpool),last,(r['stem'] or '')[:70].replace("\n"," ")))

with open(r"data\export\材料题尾板块标题候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","rid","seq","qtype","ha","pk","fin","inpool","tail","stem"]); w.writerows(tight)
print("收紧",len(tight),"在池",sum(x[7] for x in tight))
print("宽口径",len(wide),"在池",sum(x[7] for x in wide))
c.close()
