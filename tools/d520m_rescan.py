# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
# 纯说明句：相对原子质量表 / g取值 / 难度系数 / 命题范围 / 卷名说明
SPEC=re.compile(r"^(本卷|本试卷|可能用到的相对原子质量|相对原子质量|本卷试题中|g值均取|g均取|本卷平均难度|本卷命题范围|本卷系|本卷为)")
PROBE=re.compile(r"已知|如图|下列|计算|化简|解方程|填空|求|设|证明|看图|材料|阅读|诗句|不等式|函数|三角形|方程|声音|光线|温度|质量|体积|面积|角度|距离|速度|噪声|频率|振动|压强|浮力|电路|下列说法|下列做法|下列现象|下列数据|下列估测|成语|加点|温度计|弹簧测力|木块|小球|电阻|电压|物质|溶液|反应|细胞")
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    st=(r["stem"] or "").strip()
    if SPEC.match(st) and not PROBE.search(st):
        hit.append(r)
print("说明句残留:",len(hit))
for r in hit:
    print("  #%d [%s/%s] 选项长%d 答:[%s] 析长%d | %s"%(r["id"],r["qtype"],smap.get(r["resource_id"],""),len(r["options"] or ""),(r["answer"] or "")[:12],len(r["analysis"] or ""),(r["stem"] or "").replace("\n"," ")[:44]))
con.close()
