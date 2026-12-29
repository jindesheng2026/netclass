# -*- coding: utf-8 -*-
# D518 双缺候选：按 rid 集中度 + 题干判据重叠 dry
import sys, os, re, sqlite3, collections
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
import qa

con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
rows = con.execute(
    "SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1"
).fetchall()

def nz(s): return (s or "").strip()
ans_shell = re.compile(u'[(（]\\s*[1-9]\\s*[)）]')
tail_frag = re.compile(u'[+\\-－−﹣×÷=≤≥＜＞(（,，/或]$')

BAD_STEM = {'empty_stem','relic_stem','fffd','stem_garbled','bare_stem','ans_is_stem'}

per_rid = collections.defaultdict(lambda: [0,0,0])  # total, ans_miss, anl_miss
cand = []
for r in rows:
    a=nz(r["answer"]); an=nz(r["analysis"]); st=nz(r["stem"])
    per_rid[r["resource_id"]][0]+=1
    if not a: per_rid[r["resource_id"]][1]+=1
    if not an: per_rid[r["resource_id"]][2]+=1
    ans_bad=(not a) or (not ans_shell.sub(u"",a).strip()) or (tail_frag.search(a) and not re.search(u'[0-9)）。°%]$',a))
    anl_bad=(not an) or len(an)<30
    if ans_bad and anl_bad and len(st)>=6:
        chk=qa.check_q({'id':r['id'],'resource_id':r['resource_id'],'seq':0,'stem':st,
                        'qtype':r['qtype'],'answer':a,'analysis':an,'options':nz(r['options'])})
        flags={f for f,_s,_d in chk}
        bad_stem=flags & BAD_STEM
        cand.append((r['id'],r['resource_id'],r['qtype'],bad_stem,flags,st[:46].replace("\n"," "),a[:16]))

tot=len(cand)
bad=[x for x in cand if x[3]]
print("双缺候选:",tot," 题干判据同时命中:",len(bad)," 仅缺答案解析(题干完整):",tot-len(bad))

# 整卷缺失集中度：全卷答案空率 / 解析空率
full=[]
for rid,(t,am,alm) in per_rid.items():
    if t>=10:
        full.append((rid,t,am/t,alm/t))
high=[x for x in full if x[2]>=0.9 and x[3]>=0.9]
print("在池卷数(≥10题):",len(full)," 答案+解析缺失率≥90%的整卷:",len(high))
high.sort(key=lambda x:-x[1])
for rid,t,am,alm in high[:15]:
    print("  rid=%d 题数=%d 答案空率=%.0f%% 解析空率=%.0f%%"%(rid,t,am*100,alm*100))

print("\n--- 题干判据命中的真坏候选抽样 30 ---")
for x in bad[:30]:
    print("  #%d rid=%s q=%s flags=%s 答:%s 干:%s"%(x[0],x[1],x[2],",".join(sorted(x[3])),x[6],x[5]))
con.close()
