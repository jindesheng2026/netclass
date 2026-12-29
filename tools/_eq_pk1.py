import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("UPDATE questions SET pickable=1 WHERE id=1152301")
c.commit(); print("置 pickable=1 完成")
