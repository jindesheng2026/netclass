# -*- coding: utf-8 -*-
# D518 答案卷候选清单导出 dry（不写库）
import sys, os, re, sqlite3, csv, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
ANSWER_VOL=re.compile(u'(答案版|参考答案|教师版|答案卷|answer[_ ]?key|\\-答案|_答案|答案$|答案\\.|key\\.pdf|answer\\.pdf)',re.I)
EXCLUDE=re.compile(u'及答案|和答案|含答案|附答案|有答案|答案详解|答案解析|详解答案|答案与解析')
BLANK=re.compile(u'（\\s*）|\\(\\s*\\)|_{2,}|＿{2,}|□')
JUDGE=re.compile(u'判断对错|判断正误|对\\s*错|正确|错误')
LBL=re.compile(u'[A-DＡ-Ｄ][．.、]')
QM=re.compile(u'[？?]')
IMPER=re.compile(u'请|把|将|填|选|判断|计算|求|画|作|连线|比较|选择|数一数|看一看|圈|涂|分一|列式|证明|化简|估算|填空|列式计算|解答|写出|标出|连一连|口算|竖式|直接写得数|读一|说一|阅读|材料')
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
by=collections.defaultdict(list)
for r in rows: by[r["resource_id"]].append(r)
meta={r[0]:r for r in con.execute("SELECT id,name,is_answer_key,subject,grade,category,dup_of FROM resources")}

vol=[]
for rid,rs in by.items():
    m=meta.get(rid)
    if not m: continue
    name=m["name"] or ""; t=len(rs)
    if t<3: continue
    if not ANSWER_VOL.search(name) or EXCLUDE.search(name): continue
    ans=sum(1 for r in rs if nz(r["answer"])); anl=sum(1 for r in rs if len(nz(r["analysis"]))>=30)
    if ans/t>0.05 or anl/t>0.05: continue
    sig=0
    for r in rs:
        st=nz(r["stem"]); op=nz(r["options"]).strip("[] ").strip("'\"")
        if any([BLANK.search(st),JUDGE.search(st),LBL.search(st),QM.search(st),IMPER.search(st),op,r["qtype"]=="choice"]): sig+=1
    if sig/t<=0.10:
        vol.append((rid,t,sig/t,m["is_answer_key"],name,m["subject"],m["grade"],m["dup_of"],[r["id"] for r in rs]))

out=os.path.join(ROOT,"data","export","d518_ansvol.csv")
os.makedirs(os.path.dirname(out),exist_ok=True)
with open(out,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f)
    w.writerow(["rid","题数","信号率","is_key","subject","grade","dup_of","name","qids"])
    for x in sorted(vol,key=lambda z:-z[1]):
        w.writerow([x[0],x[1],"%.2f"%x[2],x[3],x[4],x[5],x[7],x[6],",".join(map(str,x[8]))])
print("导出",len(vol),"卷",sum(x[1] for x in vol),"题 ->",out)
# 均匀抽 8 卷各 1 条 stem 复核
import statistics
idx=[0,len(vol)//7,2*len(vol)//7,3*len(vol)//7,4*len(vol)//7,5*len(vol)//7,6*len(vol)//7,len(vol)-1]
for i in sorted(set(idx)):
    x=sorted(vol,key=lambda z:-z[1])[i]
    r=con.execute("SELECT stem FROM questions WHERE id=?",(x[8][0],)).fetchone()
    print("  rid=%d 题=%d | %s"%(x[0],x[1],x[5]))
    print("      样:",nz(r['stem'])[:60].replace("\n"," "))
con.close()
