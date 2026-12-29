# -*- coding: utf-8 -*-
# D518 新漏网族：答案段串成题干（answer/analysis 空，题干是编号答案串）dry
import sys, os, re, sqlite3, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
# 题干开头即小问编号，且含多个答案标号/选项字母；像答案页
LEAD=re.compile(u'^[\\s（(]\\s*[1-9]\\s*[)）]')
NUMANS=re.compile(u'[（(]\\s*[1-9]\\s*[)）]')
OPTLET=re.compile(u'[A-DＡ-Ｄ]\\s*[和与、,，]\\s*[A-DＡ-Ｄ]|答案|解析|故选|选[ A-DＡ-Ｄ]')
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    st=nz(r["stem"]); a=nz(r["answer"]); an=nz(r["analysis"])
    if a or len(an)>=30: continue
    if len(st)<8: continue
    lead=bool(LEAD.match(st))
    nnum=len(NUMANS.findall(st))
    hasopt=bool(OPTLET.search(st))
    if lead and nnum>=2 and (hasopt or nnum>=3):
        hit.append((r['id'],r['resource_id'],r['qtype'],nnum,st[:52].replace("\n"," ")))
print("答案段串题干候选:",len(hit))
qc=collections.Counter(x[2] for x in hit)
print("qtype:",dict(qc.most_common()))
for x in hit[:30]:
    print("  #%d rid=%s q=%s 编号=%d 干:%s"%(x[0],x[1],x[2],x[3],x[4]))
con.close()
