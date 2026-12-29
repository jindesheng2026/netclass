# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
HEAD=re.compile(r"^\s*[一二三四五六七八九十]+[、.．]\s*(选择题|填空题|解答题|计算题|证明题|多选题|判断题|实验题|阅读题|单项选择|基础)")
SCORING=re.compile(r"本部分共|每小题|共\s*[0-9]+\s*分|答题卡|只有一个|四个选项|将正确|本大题")
NOTICE=re.compile(r"^(答题时|答题前|考生注意|请考生|本试卷|考试范围|测试范围|注意事项|试卷说明|本卷|温馨提示|亲爱的同学|同学们：|填写姓名|准考证号)")
NOTICE2=re.compile(r"考生|答题卷|试卷|草稿纸|开卷|命题范围|相对原子质量|难度系数|准考证|姓名|题号顺序|水笔|涂改液|作文格|答题卡|作图|铅笔|作答|试题卷|答题位置|答题区域|考试结束|得分|评卷|密封|班级|学号|座位号")
PROBE=re.compile(r"已知|如图|下列|计算|化简|解方程|填空|求|设|证明|看图|材料|阅读|诗句|不等式|函数|三角形|方程|声音|光线|温度|质量|体积|面积|角度|距离|速度|天气|噪声|频率|振动|压强|浮力|电路|实验|下列说法|下列做法|下列现象|下列数据|下列估测|成语|加点|温度计|弹簧测力|木块|小球|小车|电阻|电压|电流|化学方程|物质|溶液|反应|细胞|植物|动物|地理|历史|朝代")
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
susp=[]
for r in rows:
    st=r["stem"] or ""
    if not (HEAD.search(st) and SCORING.search(st)) and not NOTICE.search(st): continue
    rest=st
    m=NOTICE.match(rest)
    if m: rest=rest[m.end():]
    m2=HEAD.search(rest)
    if m2 and SCORING.search(rest): rest=rest[m2.end():]
    if PROBE.search(rest): continue
    susp.append(r)
print("纯须知候选(无题面 probe):",len(susp))
for r in susp:
    print("  #%d [%s/%s] 选项长%d 答:[%s] | %s"%(r["id"],r["qtype"],smap.get(r["resource_id"],""),len(r["options"] or ""),(r["answer"] or "")[:12],(r["stem"] or "").replace("\n"," ")[:46]))
con.close()
