# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
QPROBE=re.compile(r"已知|如图|下列|计算|化简|解方程|解不等式|填空|求|设|证明|看图|材料|阅读|诗句|不等式|函数|三角形|方程|声音|光线|温度|质量|体积|面积|角度|距离|速度|噪声|频率|振动|压强|浮力|电路|下列说法|下列做法|下列现象|下列数据|下列估测|成语|加点|温度计|弹簧测力|木块|小球|电阻|电压|物质|溶液|反应|细胞|植物|动物|比较|判断|选择|列式|画图|作图|探究|实验|统计|概率|几何|应用题|计算题|翻译|简述|连线|图形|自然数|加工|细菌|真菌|句子|线段|比例|百分数|分数|小数|抛物线|反比例|正比例|向量|根据|概括|简述|是什么|作用|原因|赏析|分析|谈谈|理解|如何理解|为什么")
PURE_MATH=re.compile(r"^\s*[\(（]?\d+[\)）]?\s*[+\-×÷*/=\.\s\d\(\)【】IMG:p58318_097png,，、。]*$")
rows=con.execute("SELECT id,resource_id,qtype,cond_reason,stem,options,answer,analysis FROM questions WHERE pickable=1 AND coalesce(trim(cond_reason),'')<>'' AND coalesce(cond_bad,0)=0").fetchall()
final=[]
for r in rows:
    st=r["stem"] or ""
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    has_opt=isinstance(opts,list) and len(opts)>=2
    ae=not (r["answer"] or "").strip(); xae=not (r["analysis"] or "").strip()
    if QPROBE.search(st) or has_opt or not ae or not xae or PURE_MATH.search(st): continue
    final.append(r)
print("=== rid 23363 全部 ===")
for r in final:
    if r["resource_id"]==23363:
        print("  #%d | %s"%(r["id"],(r["stem"] or "").replace("\n"," ")[:40]))
print("\n=== 随机20 ===")
import random; random.seed(183)
for r in random.sample(final,20):
    print("  #%d rid%d [%s] | %s"%(r["id"],r["resource_id"],r["qtype"],(r["stem"] or "").replace("\n"," ")[:38]))
con.close()
