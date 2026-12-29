import sqlite3,re,json
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
IMG=re.compile(r'【IMG:([^】]*)】')
for qid in (230628,525041,348499,1044663,809335,326562):
    r=c.execute("select id,resource_id,stem,options from questions where id=?",(qid,)).fetchone()
    print("#%s 卷%s"%(r['id'],r['resource_id']))
    print("  T:",(r['stem'] or '')[:100].replace(chr(10),' '))
    print("  O:",(r['options'] or '')[:150])
