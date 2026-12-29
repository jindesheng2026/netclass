import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    for t in ('exams','make_papers','paper_drafts','paper_templates','plans'):
        cols=[r[1] for r in c.execute('PRAGMA table_info(%s)'%t).fetchall()]
        print(t,cols)
