import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    c.execute('delete from questions where resource_id=735578')
    c.execute('insert into questions select * from _exp_bak')
    c.commit()
    r=c.execute('select count(*),sum(pickable),sum(has_answer) from questions where resource_id=735578').fetchone()
    print('已回滚 题',r[0],'池内',r[1],'有答案',r[2])
    print('全库池内',c.execute('select sum(pickable) from questions').fetchone()[0])
