import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
row=db.q1("select * from questions where resource_id=731663 and id=1849678")
for k in row.keys(): print(k, "=", repr(row[k])[:60])
print("-"*50)
sql=db.q1("select sql from sqlite_master where name='questions'")
print(sql["sql"][:2600])
