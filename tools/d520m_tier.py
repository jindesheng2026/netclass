# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
HEAD=re.compile(r"^\s*[一二三四五六七八九十]+[、.．]\s*(选择题|填空题|解答题|计算题|证明题|多选题|判断题|实验题|阅读题|单项选择|基础)")
SCORING=re.compile(r"本部分共|每小题|共\s*[0-9]+\s*分|答题卡|只有一个|四个选项|将正确|本大题")
NOTICE=re.compile(r"^(答题时|答题前|考生注意|请考生|本试卷|考试范围|测试范围|注意事项|试卷说明|本卷|温馨提示|亲爱的同学|同学们：|填写姓名|准考证号|考场周围|考场内)")
QPROBE=re.compile(r"已知|如图|若|下列|计算|化简|解方程|填空|求|设|证明|看图|材料|阅读|诗句|不等式|函数|三角形|方程|声音|光线|温度|质量|体积|面积|角度|距离|速度|天气|噪声|频率|振动|压强|浮力|电路|实验|下列说法|下列做法|下列现象|下列数据|下列估测|古诗|诗句|成语|加点")
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
A=[]; B=[]
for r in rows:
    st=r["stem"] or ""
    is_head=bool(HEAD.search(st) and SCORING.search(st))
    is_notice=bool(NOTICE.search(st))
    if not (is_head or is_notice): continue
    # 剥开头须知句/大题头句
    rest=st
    m=NOTICE.match(rest)
    if m: rest=rest[m.end():]
    m2=HEAD.search(rest)
    if m2 and SCORING.search(rest): rest=rest[m2.end():]
    rest=re.sub(r"[；;。.，,、\s一-龥]*?(?:本大题|本部分)共[0-9]+小题[^。；;]*[。；;]?","",rest)
    zh=len(re.findall(u"[一-龥]",rest))
    probe=bool(QPROBE.search(rest))
    has_img="【IMG:" in rest
    if probe or zh>=12:
        B.append((r,rest[:30]))
    else:
        A.append((r,is_head,has_img,zh))
print("A 纯须知/大题头残片:",len(A)," B 后部接题面:",len(B))
print("\nA 档:")
for r,hd,img,zh in A:
    print("  #%d [%s/%s] 大题头=%d 图=%d 中文%d 答:[%s] | %s"%(r["id"],r["qtype"],smap.get(r["resource_id"],""),hd,img,zh,(r["answer"] or "")[:10],(r["stem"] or "").replace("\n"," ")[:40]))
print("\nB 档(误报候选):")
for r,rest in B:
    print("  #%d [%s] 残:[%s]"%(r["id"],r["qtype"],rest))
con.close()
