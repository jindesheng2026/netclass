import sqlite3
con=sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.execute("update questions set txt_bad=0, txt_reason='' where txt_bad=1")
con.commit()
print("清掉 txt_bad 标记(数学行已删):", con.execute("select count(*) from questions where txt_bad=1").fetchone()[0])
