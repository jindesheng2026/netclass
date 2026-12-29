import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    t=[r[0] for r in c.execute("select name from sqlite_master where type='table'").fetchall()]
    print([x for x in t if 'flag' in x.lower() or 'qc' in x.lower() or 'issue' in x.lower()])
    for tb in [x for x in t if 'flag' in x.lower()]:
        print(tb,[r[1] for r in c.execute('PRAGMA table_info(%s)'%tb).fetchall()], c.execute('select count(*) from %s'%tb).fetchone()[0])
