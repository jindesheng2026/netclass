# -*- coding: utf-8 -*-
import sqlite3, sys, io, re, csv, json
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
cur=con.cursor()
rows=cur.execute("SELECT id,resource_id rid,seq,qtype,stem,options,answer,pickable,is_final,opts_bad FROM questions WHERE qtype='choice'").fetchall()
print("choice 题数", len(rows))

# 选项串题：某选项超长(>18字)且含下题题干引导词
lead=re.compile(r"(计算|解方程|解不等式|求证|证明|如图|已知|化简|因式分解|求|下列|若|当)")
D=[]
for r in rows:
    try: opts=json.loads(r["options"] or "[]")
    except Exception: opts=[]
    if not isinstance(opts,list): continue
    pool=(r["pickable"]==1 and r["is_final"]==0 and (r["opts_bad"] or 0)==0)
    for i,o in enumerate(opts):
        o=str(o)
        if len(o)>18 and lead.search(o):
            D.append((r["id"],r["rid"],r["seq"],i,o[:60],r["answer"],"在池" if pool else "池外"))
            break
print("选项串题候选 总", len(D), "在池", sum(1 for x in D if x[-1]=="在池"))

# 向量散落：stem/answer 含 uuur/ur/箭头残片 或 变量后孤立 r
V=[]
for r in rows:
    pass
rows2=cur.execute("SELECT id,resource_id rid,seq,qtype,stem,answer,pickable,is_final FROM questions WHERE qtype IN ('fill','solve')").fetchall()
for r in rows2:
    s=(r["stem"] or "")+(r["answer"] or "")
    if re.search(r"uuur|u A|u B|ur\b|⃑|⃗", s) or ("r r" in s):
        pool=(r["pickable"]==1 and r["is_final"]==0)
        V.append((r["id"],r["rid"],r["seq"],r["qtype"],(r["stem"] or "")[:80],r["answer"],"在池" if pool else "池外"))
print("向量记号散落候选 总", len(V), "在池", sum(1 for x in V if x[-1]=="在池"))

base=r"E:\jin\netclass\data\export"
with open(rf"{base}\选项串入下题残文候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","rid","seq","opt_idx","option","answer","pool"]); w.writerows(D)
with open(rf"{base}\向量记号散落候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","rid","seq","qtype","stem","answer","pool"]); w.writerows(V)
print("导出完成")
con.close()
