# -*- coding: utf-8 -*-
# D518 双缺候选三档 dry：非考题段(讲义/例句) / 真考漏答 / 其他
import sys, os, re, sqlite3, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row

def nz(s): return (s or "").strip()
ans_shell=re.compile(u'[(（]\\s*[1-9]\\s*[)）]')
tail_frag=re.compile(u'[+\\-－−﹣×÷=≤≥＜＞(（,，/或]$')
IM=re.compile(u'【IMG:[^】]+】')
OPT_LBL=re.compile(u'[A-DＡ-Ｄ][．.、]|①|②|③|④|（[A-D]）')
IMPER=re.compile(u'请|把|将|填|选|判断|计算|求|画|作|连线|比较|选择|数一数|看一看|圈|涂|分一|列式|证明|化简|估算|填空|选择题|判断对错|列式计算|解答|举例|写出|标出|连一连')
QM=re.compile(u'[？?]')

rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
buck=collections.Counter(); samples={k:[] for k in ("nonq","real","choice_noopt")}
for r in rows:
    st=nz(r["stem"]); a=nz(r["answer"]); an=nz(r["analysis"]); op=nz(r["options"])
    if len(st)<6: continue
    ans_bad=(not a) or (not ans_shell.sub(u"",a).strip()) or (tail_frag.search(a) and not re.search(u'[0-9)）。°%]$',a))
    anl_bad=(not an) or len(an)<30
    if not (ans_bad and anl_bad): continue
    op_clean=op.strip("[] ")
    has_opt = bool(op_clean) and op_clean!="''" and op_clean!='""'
    has_lbl=bool(OPT_LBL.search(st))
    has_qm=bool(QM.search(st))
    has_imp=bool(IMPER.search(st))
    if r["qtype"]=="choice" and not has_opt:
        buck["choice_noopt"]+=1
        if len(samples["choice_noopt"])<20: samples["choice_noopt"].append((r['id'],r['resource_id'],st[:48].replace("\n"," ")))
    elif has_qm or has_imp or has_lbl:
        buck["real"]+=1
        if len(samples["real"])<20: samples["real"].append((r['id'],r['resource_id'],r['qtype'],st[:48].replace("\n"," ")))
    else:
        buck["nonq"]+=1
        if len(samples["nonq"])<30: samples["nonq"].append((r['id'],r['resource_id'],r['qtype'],st[:50].replace("\n"," ")))

print("双缺候选分档:",dict(buck))
for k,arr in samples.items():
    print("\n--- %s 抽样 ---"%k)
    for x in arr: print("  #%d rid=%s %s"%(x[0],x[1],(x[2] if len(x)>3 else '')), x[-1])
con.close()
