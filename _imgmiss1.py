import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    if not c.execute("select count(*) from sqlite_master where name='_imgmiss_bak'").fetchone()[0]:
        c.execute("create table _imgmiss_bak as select * from questions where id=1728123"); c.commit()
    c.execute("update questions set pickable=0,txt_bad=?,txt_reason=? where id=1728123",
              ['题干如图但题干无图引用','题干说「如图」，images 数组有 1 张图但题干未插 【IMG】，前端题干区无图'])
    c.commit()
    print('已出池；池内',c.execute('select sum(pickable) from questions').fetchone()[0])
