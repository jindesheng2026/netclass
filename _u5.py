import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
print("pickable", db.q1("select count(*) n from questions where pickable=1")["n"])
print("S05bak", db.q1("select count(*) n from _qc_S05_bak")["n"] if db.q1("select name from sqlite_master where name='_qc_S05_bak'") else "无")
print("S06bak", db.q1("select count(*) n from _qc_S06_bak")["n"] if db.q1("select name from sqlite_master where name='_qc_S06_bak'") else "无")
print("txt_reason统一质检", db.q1("select count(*) n from questions where txt_reason like '统一质检%'")["n"])
