import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str
c.execute("update questions set opts_bad=0 where id=1965424"); c.commit()
print('cleared')
