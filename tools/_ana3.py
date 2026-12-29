import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
pats=["%本题共 9 小题%","%本题共9小题%","%共 64 分%","%共64分%","%三、解答题%"]
for p in pats:
    for col in ("stem","analysis"):
        n=c.execute("select count(*) from questions where pickable=1 and %s like ?"%col,(p,)).fetchone()[0]
        if n: print("%s %s: %d"%(col,p,n))
print("--- 命中明细 ---")
seen=set()
for r in c.execute("select id,resource_id,seq,stem,analysis from questions where pickable=1 and (analysis like '%三、解答题%' or stem like '%三、解答题%' or analysis like '%共 64 分%')"):
    if r['id'] in seen: continue
    seen.add(r['id'])
    print("#%d 卷%d seq=%s"%(r['id'],r['resource_id'],r['seq']))
    print("  stem:",repr((r['stem'] or '')[:100]))
    print("  ana :",repr((r['analysis'] or '')[-150:]))
print("--- 2n3 -18n 全库 ---")
for r in c.execute("select id,resource_id,seq,pickable from questions where stem like '%2n3 -18n%' or analysis like '%2n3 -18n%'"):
    print(" #%d 卷%d seq=%s pick=%s"%(r[0],r[1],r[2],r[3]))
