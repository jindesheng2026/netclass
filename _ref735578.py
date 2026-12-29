import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    t=[r[0] for r in c.execute("select name from sqlite_master where type='table'").fetchall()]
    print('表:',[x for x in t if 'paper' in x or 'exam' in x or 'drill' in x or 'plan' in x or 'mistake' in x])
    qids=[r[0] for r in c.execute('select id from questions where resource_id=735578').fetchall()]
    print('该卷题数',len(qids))
    for tbl in ('papers','paper_items','exams','exam_items','drills','drill_items','mistakes','plan_items'):
        if tbl in t:
            try:
                n=c.execute('select count(*) from %s where qid in (%s)'%(tbl,','.join(str(x) for x in qids))).fetchone()[0]
                print(tbl,'引用',n)
            except Exception as e: print(tbl,'err',e)
