# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
HEAD=re.compile(r'【IMG:([^】\n]*)')
ok=re.compile(r'【IMG:[^】\n]{1,160}】')
EXT=re.compile(r'\.(png|jpg|jpeg|gif|bmp)$',re.I)
exist=[]; missing=[]; nodir=[]
for r in rows:
    for f in ("stem","options","answer","analysis"):
        v=r[f] or ""
        if "【IMG:" not in v: continue
        if v.count("【IMG:")-len(ok.findall(v))<=0: continue
        for m in HEAD.finditer(v):
            frag=m.group(1).strip()
            after=v[m.start():m.start()+200]
            if "】" in after[:len(frag)+3]: continue
            fn=frag if EXT.search(frag) else frag+".png"
            p=os.path.join(MED,str(r["resource_id"]),fn)
            if not os.path.isdir(os.path.join(MED,str(r["resource_id"]))):
                nodir.append((r["id"],r["resource_id"],frag))
            elif os.path.isfile(p):
                exist.append((r["id"],r["resource_id"],fn))
            else:
                missing.append((r["id"],r["resource_id"],fn))
print("精确存在(可闭合):",len(exist)," 缺失(图未落地):",len(missing)," 无目录:",len(nodir))
print("存在样例:")
for x in exist[:15]: print("  #%d rid=%s %s"%x)
print("缺失样例:")
for x in missing[:10]: print("  #%d rid=%s %s"%x)
con.close()
