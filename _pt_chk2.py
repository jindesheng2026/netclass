import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    for qid in (1937535,1745367,1913209):
        r=c.execute('select stem,pickable,txt_bad from questions where id=?',[qid]).fetchone()
        print(qid,'pickable=%s txt_bad=%s'%(r[1],r[2]))
        print('   ',(r[0] or '')[-60:].replace('\n','⏎'))
    print('_page_bak3',c.execute('select count(*) from _page_bak3').fetchone()[0])
    print('池内',c.execute('select sum(pickable) from questions').fetchone()[0])
    print('总题',c.execute('select count(*) from questions').fetchone()[0])
    r=c.execute("select stem from questions where id=1293").fetchone()
    print('1293 校验(应含50页):', '50页' in (r[0] or ''))
