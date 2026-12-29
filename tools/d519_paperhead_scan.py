# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
# 卷须知词
HEAD=re.compile(r'全卷包括|全卷共|满分\s*\d+\s*分|共\s*\d+\s*分钟|分钟\s*，|选择题\s*[，、]|非选择题|答题卡|密封|装订线|姓名\s*班级|班级\s*学号|考号|座位号|第\s*[1-9]\d*\s*题|一、|二、|三、|四、|五、|六、')
# 考题信号
SIG=re.compile(r'[?？]|（\s*）|\(\s*\)|_{3,}|□|A．|A\.|求|计算|化简|证明|选择|填空|判断|列式|解方程|解不等式|作图|画图|读一|看图|简述|回答|写出|比较|判断下列')
rows=con.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    st=(r["stem"] or "").strip()
    if len(st)<6: continue
    try: o=json.loads(r["options"] or "[]")
    except: o=[]
    ans=(r["answer"] or "").strip(); anl=(r["analysis"] or "").strip()
    if not HEAD.search(st): continue
    if SIG.search(st): continue
    if len(o)>=2: continue
    if ans or anl: continue
    hit.append((r["id"],r["resource_id"],r["qtype"],len(st),st[:70].replace("\n"," ")))
print("卷须知残片候选:",len(hit))
for x in hit[:40]: print("  #%d rid=%s [%s] 字=%d %s"%x)
con.close()
