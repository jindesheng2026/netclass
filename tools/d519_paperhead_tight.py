# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
HEAD=re.compile(r'全卷包括|全卷共|满分\s*\d+\s*分|共\s*\d+\s*分钟|分钟\s*，|答题卡|密封线|装订线')
# 学科考题词（放宽）
SIG=re.compile(r'[?？]|（\s*）|\(\s*\)|_{3,}|□|求|计算|化简|证明|选择|填空|判断|列式|解方程|解不等式|作图|画图|连线|连一连|默写|拼读|拼写|单词|阅读|古诗|文言|作文|短文|字母|算式|方程|函数|几何|三角形|如图|下图|曲线|装置|实验|现象|密度|压强|方程|不等式|代数式|分式|根式|坐标|角度|长度|质量|体积|温度|速度|电路|电阻|化学|细胞|动物|植物|地理|山脉|河流|朝代|历史|人物|古诗|词语|成语|病句|修辞')
rows=con.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    st=(r["stem"] or "").strip()
    if len(st)>80: continue
    try: o=json.loads(r["options"] or "[]")
    except: o=[]
    ans=(r["answer"] or "").strip(); anl=(r["analysis"] or "").strip()
    if not HEAD.search(st): continue
    if SIG.search(st): continue
    if len(o)>=2 or ans or anl: continue
    hit.append((r["id"],r["resource_id"],r["qtype"],len(st),st))
print("收紧后纯须知候选:",len(hit))
for x in hit: print("  #%d rid=%s [%s] 字=%d :: %s"%(x[0],x[1],x[2],x[3],x[4].replace("\n"," ")))
con.close()
