# -*- coding: utf-8 -*-
# D520-A 可截断修复子集 dry：构造截断后 options，抽样核验
import sqlite3, os, sys, re, json, csv, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IMG=qa.IMG_RE
TAIL=re.compile(r'巩固训练|课堂练习|专项训练|随堂练习|课后作业|变式训练|知识要点|要点梳理|例题讲解|基础过关|能力提升练?|拓展延伸|题组[一二三四五六七八九十\d]|题型[一二三四五六七八九十\d]|例题')
# 既有残文/塌陷信号
def resid_hit(s):
    return bool(qa._OPT_RESID_B.search(s) or qa._OPT_RESID_D.search(s))
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1 AND qtype IN ('choice','multi')").fetchall()
def opts(op):
    try:
        o=json.loads(op); return o if isinstance(o,list) else []
    except Exception: return []
def trim_opt(t):
    """返回截断后选项字符串；不可截返回 None。按正文首个栏目词位置在原文定位。"""
    body=IMG.sub("",t)
    m=TAIL.search(body)
    if not m: return t, False
    pre_body=body[:m.start()].strip()
    if len(pre_body)<2: return None
    if TAIL.search(pre_body) or resid_hit(pre_body): return None
    # 在原文定位：正文前缀对应的原文片段（图穿插），简单按正文前缀末字位置切
    # 直接找栏目词在原文 t 中的位置
    mw=TAIL.search(t)
    if not mw: return None
    new=t[:mw.start()].rstrip()
    if not IMG.sub("",new).strip(): return None
    return new, True

fix=[]; hold=[]
for r in rows:
    o=opts(r["options"])
    if not o: continue
    ans=qa._nz(r["answer"])
    if not re.fullmatch(r'[A-D]{1,4}',ans): hold.append((r,"空/异常答案")); continue
    changed=False; ok=True; new_o=list(o)
    for i,t in enumerate(o):
        t=str(t or "")
        if not TAIL.search(t): continue
        tr=trim_opt(t)
        if tr is None: ok=False; break
        new_o[i],ch=tr
        changed=changed or ch
    if not ok: hold.append((r,"主体残文/塌陷")); continue
    if changed: fix.append((r,new_o))
    else: hold.append((r,"无变化"))

print("可截断修复子集:",len(fix))
print("留档:",len(hold),dict((k,sum(1 for _,x in hold if x==k)) for k in set(x for _,x in hold)))
random.seed(5)
print("\n==== 修复后抽样 20 ====")
for r,new_o in random.sample(fix,min(20,len(fix))):
    print("\n#%d 答:[%s]"%(r["id"],qa._nz(r["answer"])))
    print("  干:",(r["stem"] or "").replace("\n"," ")[:30])
    print("  新选:",json.dumps(new_o,ensure_ascii=False)[:100])
# 导出
out=os.path.join(ROOT,"data","export","d520a_fix_dry.csv")
with open(out,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","seq","answer","options_old","options_new"])
    for r,new_o in fix:
        w.writerow([r["id"],r["resource_id"],r["seq"],r["answer"],r["options"],json.dumps(new_o,ensure_ascii=False)])
print("\n导出:",out)
con.close()
