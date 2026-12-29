# -*- coding: utf-8 -*-
# D518 收紧：剔多小问动作考题，剩真答案段候选 dry
import sys, os, re, sqlite3, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
LEAD=re.compile(u'^[\\s（(]\\s*[1-9]\\s*[)）]')
NUMANS=re.compile(u'[（(]\\s*[1-9]\\s*[)）]')
# 动作指令：出现即判为真考题多小问
ACTION=re.compile(u'画|平移|旋转|绕|补全|补画|连线|连一连|数一数|看一看|圈|涂|摆|折|量|剪|拼|简述|概括|结合文章|阅读材料|默写|填一填|选一选|判断|证明|列式|计算|化简|估算|请|把|将|比较|选择|读出|写出|标出|在图|方格|示意图|示意图|____________|_{2,}')
OPTLET=re.compile(u'[A-DＡ-Ｄ]\\s*[和与、,，]\\s*[A-DＡ-Ｄ]|故选|选[ A-DＡ-Ｄ]|答案：|【答案】')
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
ansseg=[]; action_q=[]
for r in rows:
    st=nz(r["stem"]); a=nz(r["answer"]); an=nz(r["analysis"])
    if a or len(an)>=30 or len(st)<8: continue
    if not LEAD.match(st): continue
    nnum=len(NUMANS.findall(st))
    if nnum<2: continue
    if ACTION.search(st):
        action_q.append((r['id'],r['resource_id'],st[:46].replace("\n"," ")))
    else:
        ansseg.append((r['id'],r['resource_id'],r['qtype'],nnum,bool(OPTLET.search(st)),st[:54].replace("\n"," ")))
print("动作多小问考题(剔出):",len(action_q)," 真答案段候选:",len(ansseg))
# 按 rid 聚合：答案段集中在哪些卷
rc=collections.Counter(x[1] for x in ansseg)
print("涉及卷数:",len(rc)," TOP卷:",rc.most_common(10))
opt=[x for x in ansseg if x[4]]
print("含选项字母/故选 的高置信:",len(opt))
print("\n--- 真答案段抽样 30 ---")
for x in ansseg[:30]:
    print("  #%d rid=%s q=%s 编号=%d opt=%s 干:%s"%(x[0],x[1],x[2],x[3],x[4],x[5]))
con.close()
