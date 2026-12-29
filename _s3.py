import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    for rid in (734433,736546,731237):
        r = c.execute('select question_count,parse_status from resources where id=?',[rid]).fetchone()
        q = c.execute('select count(*),sum(pickable),sum(has_answer) from questions where resource_id=?',[rid]).fetchone()
        print('rid=%s resources.qc=%s status=%s | 现实 题%s 可抽%s 答案%s' % (rid,r[0],r[1],q[0],q[1],q[2]))
    print('_recut_bak 存在?', c.execute("select count(*) from sqlite_master where name='_recut_bak'").fetchone()[0])
