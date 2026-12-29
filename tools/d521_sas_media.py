# -*- coding: utf-8 -*-
import sqlite3, os, re, sys
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options,q.analysis
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='stem_answer_shell' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
ASK=re.compile(u"求|问|计算|化简|选择|填空|判断|如图|已知|下列|多少|为什么|画出|比较|解方程|求证|证明|列式|看图|读表|根据材料|阅读下文|短文|对话|听录音|填序号|正确的是|错误的是|图中|表中|实验|探究|怎样|哪几|几点|求出")
def dirlist(rid):
    out={}
    for sub in ["","media_orig","media_bak","media_ads_removed","_audit_media","_dbg_media"]:
        d=os.path.join(ROOT,"data",sub,"media",str(rid)) if sub else os.path.join(MED,str(rid))
        if os.path.isdir(d): out[sub or "main"]=len(os.listdir(d))
    return out
bad,hold=[],[]
for r in rows:
    s=r["stem"] or ""; a=(r["answer"] or "").strip(); n=(r["analysis"] or "").strip()
    opts=r["options"] or "[]"; refs=IMG.findall(s); ask=bool(ASK.search(s))
    empty=(not a) and (not n) and opts in ("[]","","null")
    dl=dirlist(r["rid"])
    has_media=any(v>0 for v in dl.values())
    if empty and not ask and not refs:
        if has_media: hold.append((r,dl))
        else: bad.append(r)
    elif empty and refs:
        hold.append((r,dl))
    else:
        hold.append((r,dl))
print("图文双丢(目录无图) 出池候选",len(bad))
print("rid目录有图/有图引用 留档",len(hold))
print("\n--- 出池候选 rid 目录样例 ---")
for r in bad[:10]: print("  #%d rid=%s S=%s"%(r["id"],r["rid"],(r["stem"] or "")[:45].replace("\n"," ")))
print("\n--- 留档 rid 目录文件数样例 ---")
for r,dl in hold[:10]: print("  #%d rid=%s %s S=%s"%(r["id"],r["rid"],dl,(r["stem"] or "")[:35].replace("\n"," ")))
con.close()
