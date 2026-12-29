import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
qs=[("analysis","%提公因式法%","%平方差%"),
    ("analysis","%(n-3)(n+3)%",None),
    ("stem","%提公因式法%","%平方差%")]
for col,a,b in qs:
    sql="select id,resource_id,seq,qtype,substr(stem,1,80) s,substr(analysis,1,100) a,pickable,has_answer from questions where %s like ?"%col
    args=[a]
    if b: sql+=" and %s like ?"%col; args.append(b)
    sql+=" limit 3"
    rows=list(c.execute(sql,args))
    print("---",col,a,b,"->",len(rows))
    for r in rows:
        print("  #%d 卷%d seq=%s %s pick=%s has=%s" % (r['id'],r['resource_id'],r['seq'],r['qtype'],r['pickable'],r['has_answer']))
        print("    stem:",repr(r['s']))
        print("    ana :",repr(r['a']))
