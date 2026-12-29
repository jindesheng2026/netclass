import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    conn.execute("drop table if exists _q1651296_bak")
    conn.execute("create table _q1651296_bak as select id,stem,analysis from questions where id=1651296")
    r=conn.execute("select stem,analysis from questions where id=1651296").fetchone()
    stem=r[0].replace("p731756_191.png","p731756_191_trim.png")
    ana=r[1].replace("p731756_191.png","p731756_191_trim.png").replace("p731756_193.png","p731756_191_trim.png").replace("p731756_194.png","p731756_191_trim.png")
    conn.execute("UPDATE questions SET stem=?,analysis=? WHERE id=1651296",(stem,ana)); conn.commit()
    print("1651296 已修；stem 图:",stem.count("【IMG:"),"ana 图:",ana.count("【IMG:"))
    print("  分析里 trim 引用次数:",ana.count("p731756_191_trim.png"))
