import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    for rid in (731640, 46218, 738301):
        rows = c.execute('select seq,substr(stem,1,46),substr(coalesce(answer,""),1,30),has_answer,pickable from questions where resource_id=? order by seq limit 6',[rid]).fetchall()
        print('=== rid=%s 库内前6题' % rid)
        for r in rows:
            print('  seq=%s ans=%r has=%s pick=%s | %s' % (r[0],r[2],r[3],r[4],(r[1] or '').replace('\n',' ')))
        s = c.execute('select count(*), sum(has_answer), sum(pickable) from questions where resource_id=?',[rid]).fetchone()
        print('  合计 题%s 有答案%s 可抽%s' % tuple(s))
