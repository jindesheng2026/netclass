import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("可组卷卷数:", c.execute("select count(distinct resource_id) from questions where pickable=1").fetchone()[0])
