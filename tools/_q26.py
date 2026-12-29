import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("--- 含 \\frac 的题干 ---")
for r in c.execute("select id,substr(stem,1,90) from questions where stem like '%\\frac%' limit 5"):
    print(" ",r[0],r[1].replace("\n"," "))
print("--- 含 又 的带分数 ---")
for r in c.execute("select id,substr(stem,1,90) from questions where stem like '%又%' and stem like '%分之%' limit 5"):
    print(" ",r[0],r[1].replace("\n"," "))
print("--- 你报的这道选项 ---")
print(c.execute("select options from questions where id=1217790").fetchone()[0])
print("--- 全库选项形如 数字 空格 数字 空格 数字 ---")
rows=c.execute("select id,resource_id,stem,options,answer from questions where pickable=1 and options is not null and options!='[]'").fetchall()
pat=re.compile(r'^\d+ \d+ \d+$')
hit=[r for r in rows if any(pat.match(o.strip()) for o in __import__("json").loads(r[3]))]
print("命中",len(hit),"题 /",len(set(r[1] for r in hit)),"卷")
for r in hit[:8]: print("  #%d 卷%d %s ans=%s"%(r[0],r[1],r[3][:80],r[4]))
