# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
NOTICE=re.compile(r"^\s*(答题时|答题前|考生|本试卷|本卷|考试范围|注意事项|试卷说明|温馨提示|亲爱的同学|同学们)")
HEAD=re.compile(r"[一二三四五六七八九十]+[、.．]\s*(选择题|填空题|解答题|计算题|单项选择|单项技能|基础|实验题)")
QNUM=re.compile(r"(?:^|\s)([0-9]{1,2})[．.、]")
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer FROM questions WHERE pickable=1").fetchall()
fix=[]
for r in rows:
    st=(r["stem"] or "").strip()
    if not NOTICE.match(st) and not HEAD.search(st[:20]): continue
    ms=list(QNUM.finditer(st))
    if not ms: continue
    body=st[ms[0].start():].strip()
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    if len(body)>=8 and isinstance(opts,list) and len(opts)>=2:
        fix.append((r,body[:34]))
print("可剥头完整题:",len(fix))
random.seed(131)
for r,b in random.sample(fix,min(25,len(fix))):
    print("  #%d [%s] 选%d 答:[%s] 剥后:[%s]"%(r["id"],r["qtype"],len(json.loads(r["options"] or "[]") or []),(r["answer"] or "")[:10],b))
con.close()
