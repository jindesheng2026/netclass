import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    r=c.execute('select count(*),sum(pickable),sum(has_answer) from questions where resource_id=735578').fetchone()
    print('现状 题%s 池内%s 有答案%s'%r)
    for row in c.execute('select seq,substr(stem,1,60),pickable,has_answer,txt_bad from questions where resource_id=735578 order by seq').fetchall():
        print(row[0],'|',row[2],row[3],'|',repr(row[1])[:60],'|',row[4])
    print('resources:',c.execute('select question_count,parse_status from resources where id=735578').fetchone())
