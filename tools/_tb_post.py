import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("pickable=0:", c.execute("select count(*) from questions where pickable=0").fetchone()[0])
print("txt_bad=1:", c.execute("select count(*) from questions where txt_bad=1").fetchone()[0])
print("txt_bad=1 且 pickable=1:", c.execute("select count(*) from questions where txt_bad=1 and pickable=1").fetchone()[0])
print("公式残缺 且 pickable=1:", c.execute("select count(*) from questions where txt_reason='公式残缺' and pickable=1").fetchone()[0])
print("公式残缺 且 pickable=0:", c.execute("select count(*) from questions where txt_reason='公式残缺' and pickable=0").fetchone()[0])
