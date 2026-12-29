import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT id,stem,answer,pickable,txt_bad FROM questions WHERE id=1152301").fetchone()
print(dict(q))
print("txt_bad 总数", c.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1").fetchone()[0])
print("pickable=0", c.execute("SELECT COUNT(*) FROM questions WHERE pickable=0").fetchone()[0])
print("txt_bad&pickable=1", c.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1 AND pickable=1").fetchone()[0])
print("A类 182 题现状: 隔离", c.execute("SELECT COUNT(*) FROM questions WHERE txt_reason='公式整段切图'").fetchone()[0])
