# -*- coding: utf-8 -*-
"""池内数学题再体检：题干混入答案/解析、选项重复"""
import sqlite3, json, sys, re
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
a=b=0; n=0; samples=[]
for r in con.execute("""select q.id,q.stem,q.options from questions q join resources r on q.resource_id=r.id
        where r.subject='数学' and q.pickable=1"""):
    n+=1
    st=r["stem"] or ""
    if re.search(r'(故选|答案[：:]|解析[：:]|【分析】|【解答】)', st):
        a+=1
        if len(samples)<3: samples.append(r["id"])
    try: o=[str(x) for x in json.loads(r["options"])] if r["options"] else []
    except Exception: o=[]
    if len(o)>=4 and len(set(x.strip() for x in o))<len(o): b+=1
print("池内数学题:", n)
print("题干混入答案/解析:", a, "样例", samples)
print("选项重复:", b)
