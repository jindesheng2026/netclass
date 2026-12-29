import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    for qid in (1293,1959,2653):
        r=c.execute('select stem from questions where id=?',[qid]).fetchone()
        print(qid,':',(r[0] or '')[:90].replace('\n','|'))
    print('_page_bak2 存在:',c.execute("select count(*) from sqlite_master where name='_page_bak2'").fetchone()[0])
