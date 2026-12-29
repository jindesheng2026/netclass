import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    print('池内', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    print('总题', c.execute('select count(*) from questions').fetchone()[0])
    print('标记', c.execute("select count(*) from questions where txt_bad=?", ['题干内嵌下一题(切块错位)']).fetchone()[0])
    print('备份', c.execute('select count(*) from _qedge_bak').fetchone()[0])
    print('回滚不一致', c.execute("select count(*) from _qedge_bak b join questions q on q.id=b.qid where q.pickable=b.pickable").fetchone()[0])
