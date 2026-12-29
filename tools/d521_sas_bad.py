# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.stem,q.answer,q.options,q.analysis
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='stem_answer_shell' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
ASK=re.compile(u"求|问|计算|化简|选择|填空|判断|如图|已知|下列|多少|为什么|画出|比较|解方程|求证|证明|列式|看图|读表|根据材料|阅读下文|短文|对话|听录音|填序号|正确的是|错误的是|图中|表中|实验|探究|怎样|哪几|几点|求出")
def dirs(rid):
    res={}
    for sub in ["media","media_orig","media_bak","media_ads_removed","_audit_media","_dbg_media"]:
        d=os.path.join(ROOT,"data",sub,str(rid))
        if os.path.isdir(d): res[sub]=len(os.listdir(d))
    return res
bad=[]
for r in rows:
    s=r["stem"] or ""; a=(r["answer"] or "").strip(); n=(r["analysis"] or "").strip()
    opts=r["options"] or "[]"; refs=IMG.findall(s); ask=bool(ASK.search(s))
    empty=(not a) and (not n) and opts in ("[]","","null")
    dl=dirs(r["rid"]); has=any(v>0 for v in dl.values())
    if empty and not ask and not refs and not has:
        bad.append((r,dl))
print("出池候选",len(bad))
for r,dl in bad:
    print("#%d rid=%s dirs=%s"%(r["id"],r["rid"],dl))
    print("   %s"%(r["stem"] or "").replace("\n"," ")[:70])
con.close()
