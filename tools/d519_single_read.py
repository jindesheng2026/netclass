# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
HEAD=re.compile(r'【IMG:([^】\n]*)')
ok=re.compile(r'【IMG:[^】\n]{1,160}】')
EXT=re.compile(r'\.(png|jpg|jpeg|gif|bmp)$',re.I)
rows=con.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
single=[]
for r in rows:
    fields={f:(r[f] or "") for f in ("stem","options","answer","analysis")}
    th=sum(v.count("【IMG:") for v in fields.values())
    if th==0: continue
    to=sum(len(ok.findall(v)) for v in fields.values())
    if th-to<=0: continue
    if to==0: single.append(r)
print("单段漏图:",len(single))
for r in single:
    for f in ("stem","analysis","options","answer"):
        v=r[f] or ""
        if "【IMG:" not in v: continue
        for m in HEAD.finditer(v):
            frag=m.group(1).strip()
            after=v[m.start():m.start()+200]
            if "】" in after[:len(frag)+3]: continue
            fn=frag if EXT.search(frag) else frag+".png"
            p=os.path.join(MED,str(r["resource_id"]),fn)
            ex=os.path.isfile(p)
            print("#%d rid=%s [%s] 断「%s」磁盘=%s"%(r["id"],r["resource_id"],f,frag,ex))
con.close()
