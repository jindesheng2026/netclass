import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.execute('PRAGMA busy_timeout=300000')
q = lambda s: c.execute(s).fetchone()[0]
print('pool        ', q("select count(*) from questions where pickable=1"))
print('flag pile   ', q("select count(*) from quality_flags where flag='formula_img_pile' and active=1"))
print('bak         ', q("select count(*) from _imgsmall_out_bak"))
print('bak 与库一致', q("select count(*) from _imgsmall_out_bak b join questions q on q.id=b.qid where q.pickable=0"))
print('pool 剩余内联>=10', q("select count(*) from questions where pickable=1 and stem like '%【IMG:%'"))
