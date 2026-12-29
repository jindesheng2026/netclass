import sqlite3,re,random
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
PAT=re.compile(r'([（(])([1-9])([）)])[²³]')
rows=c.execute("select id,stem,options,answer,analysis from questions where pickable=1 and (stem like '%）²%' or stem like '%）³%' or options like '%）²%' or options like '%）³%' or analysis like '%）²%' or analysis like '%）³%')").fetchall()
random.seed(5)
for r in random.sample(rows,8):
    for f in ('stem','options','analysis'):
        t=r[f] or ''
        m=PAT.search(t)
        if m:
            print("#%d %s | %r"%(r['id'],f,t[max(0,m.start()-26):m.end()+14]))
            break
