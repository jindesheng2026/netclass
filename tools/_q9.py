import sqlite3,re,random
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
PAREN=re.compile(r'\)([23])(?![0-9])'); XPOW=re.compile(r'(?<![A-Za-z0-9])x([23])(?![0-9])',re.I)
ids=[r[0] for r in c.execute("select id from questions where pickable=1 and resource_id in (27189,47535,56693,41621,44886)")]
random.seed(1)
rows=c.execute("select id,stem,options,analysis from questions where id in (%s)"%",".join(map(str,[1287846,171252,714051,735988,747173]))).fetchall()
for r in rows:
    print("#%s"%r['id'])
    for f in ('stem','options','analysis'):
        t=r[f] or ''
        for m in re.finditer(r'.{16}\)[23](?!\d).{8}|.{16}(?<![A-Za-z0-9])[xX][23](?!\d).{8}',t):
            print("   [%s] %r"%(f,m.group(0)))
    print()
