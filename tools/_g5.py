import sqlite3,ast,sys
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("INSERT INTO settings(key,value) VALUES('pool_stages','小学,初中') ON CONFLICT(key) DO UPDATE SET value=excluded.value")
c.commit()
print('pool_stages =',c.execute("select value from settings where key='pool_stages'").fetchone())
for f in (r"E:\jin\netclass\app.py", r"E:\jin\netclass\pick_rules.py"):
    src=open(f,encoding='utf-8-sig').read()
    try:
        ast.parse(src); print('OK',f)
    except SyntaxError as e:
        print('FAIL',f,e); sys.exit(1)
