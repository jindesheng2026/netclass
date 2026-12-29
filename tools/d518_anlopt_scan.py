# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
OPT=re.compile(r'[A-D]\s*[．\.、]')
rows=con.execute("SELECT id,resource_id,seq,analysis,stem,options FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    an=nz(r["analysis"])
    if len(an)<50: continue
    tail=an[-220:]
    if len(OPT.findall(tail))>=4:
        # 本题 options 为空或短
        try: o=__import__("json").loads(r["options"] or "[]")
        except: o=[]
        hit.append((r["id"],r["resource_id"],len(an),len(o),nz(r["stem"])[:28].replace("\n"," ")))
print("尾部完整4选项组(吞下题选择):",len(hit))
for x in hit[:20]: print("  #%d rid=%s 长=%d 本题选项=%d %s"%x)
random.seed(3)
if hit:
    print("\n抽样:")
    for x in random.sample(hit,min(10,len(hit))):
        r=con.execute("SELECT analysis FROM questions WHERE id=?",(x[0],)).fetchone()
        print("  #%d :: %s"%(x[0],nz(r["analysis"])[-130:].replace("\n"," ")))
con.close()
