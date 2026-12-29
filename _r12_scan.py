import sys, json; sys.path.insert(0,r"E:\jin\netclass")
import db
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    rows=conn.execute("select id,resource_id,length(stem) ls,length(analysis) la,stem,analysis from questions where pickable=1 and length(stem)<40 and length(analysis)>250").fetchall()
print("stem<40 且 analysis>250:",len(rows))
hit=[]
for r in rows:
    a=r["analysis"]
    tail=a[-300:]
    if ("下列" in tail and ("因式分解" in tail or "各式" in tail)) or ("（1）" in tail and "（2）" in tail and ("求" in tail or "分解" in tail or "计算" in tail)):
        hit.append(r["id"])
print("疑似题干被解析吞掉:",len(hit))
json.dump(hit,open(r"E:\jin\netclass\data\export\题干被解析吞掉_20261214.json","w"),ensure_ascii=False)
for r in rows[:6]:
    print("--",r["id"],r["ls"],r["la"],"|",(r["stem"] or "")[:45].replace("\n"," "))
