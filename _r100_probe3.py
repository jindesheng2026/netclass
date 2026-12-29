# -*- coding: utf-8 -*-
import sqlite3, os, re
DB=os.path.join(r"E:\jin\netclass","data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()

res=cur.execute("SELECT id,path,dup_of FROM resources WHERE stage='初中' AND subject='数学'").fetchall()
def grade(p):
    p=p or ""
    if re.search(r"七年级|初一|7下|7上|七下|七上|7年级",p): return "七"
    if re.search(r"八年级|初二|8下|8上|八下|八上|8年级",p): return "八"
    if re.search(r"九年级|初三|9下|9上|九下|九上|9年级",p): return "九"
    return "x"
g7=[r["id"] for r in res if grade(r["path"])=="七"]
ph=",".join("?"*len(g7))
print("七年级资源",len(g7))

def cnt(where=""):
    sql=f"SELECT COUNT(*) FROM questions WHERE resource_id IN ({ph})"+(" AND "+where if where else "")
    return cur.execute(sql,g7).fetchone()[0]

print("\n== 七年级题量总览 ==")
for label,w in [("total",""),("has_answer=1","has_answer=1"),("pickable=1","pickable=1"),
  ("is_final=1","is_final=1"),("opts_bad=1","COALESCE(opts_bad,0)=1"),("cond_bad=1","COALESCE(cond_bad,0)=1"),
  ("txt_bad=1","COALESCE(txt_bad,0)=1")]:
    print(f"  {label}: {cnt(w)}")

# 在池门槛 JOIN res.dup_of null
pool=cur.execute(f"""SELECT COUNT(*) FROM questions q JOIN resources res ON res.id=q.resource_id
  WHERE q.resource_id IN ({ph}) AND q.has_answer=1 AND q.pickable=1 AND q.is_final=1
  AND COALESCE(q.opts_bad,0)=0 AND res.dup_of IS NULL""",g7).fetchone()[0]
print("  在池门槛:",pool)

print("\n== 缺陷字段取值 ==")
for col in ["txt_bad","cond_bad","opts_bad"]:
    rows=cur.execute(f"SELECT {col} v,COUNT(*) n FROM questions WHERE resource_id IN ({ph}) GROUP BY {col} ORDER BY n DESC",g7).fetchall()
    print(f" [{col}]"," ".join(f"{r['v']}={r['n']}" for r in rows))

print("\n== txt_reason / cond_reason Top ==")
for col in ["txt_reason","cond_reason"]:
    rows=cur.execute(f"SELECT {col} v,COUNT(*) n FROM questions WHERE resource_id IN ({ph}) AND COALESCE({col},'')<>'' GROUP BY {col} ORDER BY n DESC LIMIT 15",g7).fetchall()
    print(f" [{col}]")
    for r in rows: print("   ",r["n"],repr(r["v"])[:60])

# questions 全部列
cols=[r[1] for r in cur.execute("PRAGMA table_info(questions)").fetchall()]
print("\nquestions 列:",cols)
con.close()
