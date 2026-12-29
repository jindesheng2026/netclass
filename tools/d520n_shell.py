# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, random, csv
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
QPROBE=re.compile(r"已知|如图|下列|计算|化简|解方程|解不等式|填空|求|设|证明|看图|材料|阅读|诗句|不等式|函数|三角形|方程|声音|光线|温度|质量|体积|面积|角度|距离|速度|噪声|频率|振动|压强|浮力|电路|下列说法|下列做法|下列现象|下列数据|下列估测|成语|加点|温度计|弹簧测力|木块|小球|电阻|电压|物质|溶液|反应|细胞|植物|动物|比较|判断|选择|列式|画图|作图|探究|实验|统计|概率|几何|应用题|计算题|翻译|简述|连线|图形|自然数|加工|细菌|真菌|句子|线段|比例|百分数|分数|小数|抛物线|反比例|正比例|向量|根据|概括|简述|是什么|作用|原因|赏析|分析|谈谈|理解|如何理解|为什么|滑轮|绳子|线代表|连成|组装|绕线|滑轮组|火柴棒|火柴|移动|白兔|兑换|换一换|△|☆|鸡|一只|填空|想一想|填一填")
PURE_MATH=re.compile(r"^\s*[\(（]?\d+[\)）]?\s*[+\-×÷*/=\.\s\d\(\)【】IMG:p58318_097png,，、。]*$")
GUIDE=re.compile(r"想一想|填一填|思路点拨|拼一拼|摆一摆|试一试|画一画|连一连|分一分")
IMG_RE=re.compile(r"【IMG:[^】]+】")
SRC_PREFIX=re.compile(r"^\s*[（(]?\s*20\d\d\s*[·•年]")
ANS_KEY=re.compile(r"^\s*[A-G]\s+\d+[．.、]")
rows=con.execute("SELECT id,resource_id,qtype,cond_reason,stem,options,answer,analysis FROM questions WHERE pickable=1 AND coalesce(trim(cond_reason),'')<>'' AND coalesce(cond_bad,0)=0").fetchall()
final=[]; rest=[]
for r in rows:
    st=r["stem"] or ""
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    has_opt=isinstance(opts,list) and len(opts)>=2
    ae=not (r["answer"] or "").strip(); xae=not (r["analysis"] or "").strip()
    noimg=IMG_RE.sub("",st).strip()
    pure_img=(len(noimg)<=6 and re.search(r"如图|下图|上图|图所示",noimg))
    src_led=bool(SRC_PREFIX.match(st)) and len(noimg)<=12
    if QPROBE.search(st) or has_opt or not ae or not xae or PURE_MATH.search(st) or GUIDE.search(st) or pure_img or src_led or ANS_KEY.match(st):
        rest.append(r); continue
    final.append(r)
print("候选:",len(final)," 其余:",len(rest))
random.seed(197)
for r in random.sample(final,min(30,len(final))):
    print("  #%d rid%d [%s] | %s"%(r["id"],r["resource_id"],r["qtype"],(r["stem"] or "").replace("\n"," ")[:40]))
with open(os.path.join(ROOT,"data","export","d520n_shell.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","qtype","stem"])
    for r in final: w.writerow([r["id"],r["resource_id"],r["qtype"],(r["stem"] or "").replace("\n"," ")])
con.close()
