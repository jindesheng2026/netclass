import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    qids=set(str(r[0]) for r in c.execute('select id from questions where resource_id=735578').fetchall())
    tot=0
    for t in ('exams','make_papers','paper_drafts'):
        rows=c.execute('select id,question_ids from %s where question_ids is not null and question_ids<>%s'%(t,"''")).fetchall()
        n=0
        for rid,ji in rows:
            ids=set(re.findall(r'\d+',ji or ''))
            if ids & qids: n+=1
        print(t,'引用了该卷题的记录数',n,'/',len(rows)); tot+=n
    print('合计',tot)
