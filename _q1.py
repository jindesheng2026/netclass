import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    for sql in ["select count(*) n from questions",
                "select count(*) n from questions where sub like '%数学%'",
                "select count(*) n from questions where sub like '%数学%' and length(stem)>40"]:
        print(sql, '->', tuple(c.execute(sql).fetchone()))
    print([tuple(r) for r in c.execute("select sub,count(*) from questions group by sub order by 2 desc limit 8")])
