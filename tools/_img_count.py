import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
q = lambda s: c.execute(s).fetchone()[0]
print('题干带图(在池)', q("SELECT COUNT(*) FROM questions WHERE pickable=1 AND stem LIKE '%【IMG:%'"))
print('解析带图(在池)', q("SELECT COUNT(*) FROM questions WHERE pickable=1 AND analysis LIKE '%【IMG:%'"))
print('images非空(全库)', q("SELECT COUNT(*) FROM questions WHERE images IS NOT NULL AND images<>''"))
