import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
TAG=re.compile(r'[（(]\s*(?:解析版|学生版|原卷版|教师版|答案版)\s*[)）]')
print("=== 行内插入型 抽样 12 条 ===")
n=0
for r in c.execute("select id,resource_id,substr(stem,1,300) s from questions where pickable=1 and (stem like '%（解析版）%' or stem like '%（学生版）%')"):
    s=r[2] or ''
    if '\n' in s: continue
    n+=1
    if n<=4: print("#%d 卷%d %r"%(r[0],r[1],s[:200]))
print("单行型合计(前12内计数):",n)
print()
print("=== stem 像解析（语文错位）===")
q=lambda s:c.execute(s).fetchone()[0]
for pat in ["stem like '本题考查%'","stem like '本题主要考查%'","stem like '【分析】%'","stem like '【详解】%'","stem like '%故选%'","stem like '%故答案为%'"]:
    print(pat, q("select count(*) from questions where pickable=1 and "+pat))
print()
for r in c.execute("select id,resource_id,qtype,substr(stem,1,150) s,length(stem) L from questions where pickable=1 and (stem like '本题考查%') limit 3"):
    print("#%d 卷%d %s L=%d %r"%(r[0],r[1],r[2],r[4],r[3]))
