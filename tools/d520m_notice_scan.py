# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
HEAD=re.compile(r"^\s*[一二三四五六七八九十]+[、.．]\s*(选择题|填空题|解答题|计算题|证明题|多选题|判断题|实验题|阅读题)")
SCORING=re.compile(r"本部分共|每小题|共\s*[0-9]+\s*分|答题卡|只有一个|四个选项|将正确")
NOTICE=re.compile(r"^(答题时|考生注意|请考生|答题前|本试卷|考试范围|测试范围|注意事项|试卷说明|本卷|温馨提示|亲爱的同学|同学们：|一、请|填写姓名|准考证号|考场)")
QPROBE=re.compile(r"已知|如图|若|下列|计算|化简|解方程|填空|求|设|证明|看图|材料|阅读|诗句|下列说法|不等式|函数|三角形|方程")
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
head=[]; notice=[]
for r in rows:
    st=r["stem"] or ""
    if HEAD.search(st) and SCORING.search(st): head.append(r)
    elif NOTICE.search(st):
        rest=st[len(re.match(NOTICE,st).group(0)):]
        if not QPROBE.search(rest): notice.append(r)
print("大题引导行:",len(head)," 须知残片:",len(notice))
random.seed(113)
print("\n须知残片抽样30:")
for r in random.sample(notice,min(30,len(notice))):
    print("  #%d [%s/%s] 选项长%d 答:[%s] | %s"%(r["id"],r["qtype"],smap.get(r["resource_id"],""),len(r["options"] or ""),(r["answer"] or "")[:12],(r["stem"] or "").replace("\n"," ")[:42]))
con.close()
