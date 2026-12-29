# -*- coding: utf-8 -*-
# D518 整卷维度：识别"纯讲义/例句卷"（整卷无考题信号、无答案）dry
import sys, os, re, sqlite3, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
BLANK=re.compile(u'（\\s*）|\\(\\s*\\)|_{2,}|＿{2,}|□')
JUDGE=re.compile(u'判断对错|判断正误|对\\s*错|正确|错误')
LBL=re.compile(u'[A-DＡ-Ｄ][．.、]')
QM=re.compile(u'[？?]')
IMPER=re.compile(u'请|把|将|填|选|判断|计算|求|画|作|连线|比较|选择|数一数|看一看|圈|涂|分一|列式|证明|化简|估算|填空|列式计算|解答|写出|标出|连一连|口算|竖式|直接写得数|读一|说一')

rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
by=collections.defaultdict(list)
for r in rows: by[r["resource_id"]].append(r)

lect_rids=[]; mixed=[]
for rid,rs in by.items():
    t=len(rs)
    if t<10: continue
    sig=0; ans=0; anl=0
    for r in rs:
        st=nz(r["stem"]); a=nz(r["answer"]); an=nz(r["analysis"]); op=nz(r["options"]).strip("[] ").strip("'\"")
        if a: ans+=1
        if len(an)>=30: anl+=1
        if any([BLANK.search(st),JUDGE.search(st),LBL.search(st),QM.search(st),IMPER.search(st),op,r["qtype"]=="choice"]):
            sig+=1
    sigr=sig/t; ansr=ans/t; anlr=anl/t
    if sigr<=0.05 and ansr<=0.02 and anlr<=0.02:
        lect_rids.append((rid,t,sigr,ansr,anlr))
    elif ansr<=0.02 and anlr<=0.02:
        mixed.append((rid,t,sigr,ansr,anlr))

print("整卷≥10题:",len(by)," 纯讲义/例句卷(考题信号≤5% 无答案解析):",len(lect_rids))
print("混合卷(无答案但有考题信号):",len(mixed))
tot_lect=sum(x[1] for x in lect_rids)
print("纯讲义卷题数合计:",tot_lect)
lect_rids.sort(key=lambda x:-x[1])
print("\n--- 纯讲义卷 TOP 20 ---")
for rid,t,s,a,al in lect_rids[:20]:
    nm=con.execute("SELECT name,subject,grade,category FROM resources WHERE id=?",(rid,)).fetchone()
    nmd=dict(nm) if nm else {}
    print("  rid=%d 题=%d 信号=%.0f%% %s/%s | %s"%(rid,t,s*100,nmd.get('subject',''),nmd.get('grade',''),nmd.get('name','')[:30]))
con.close()
