import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
print("bak行", db.q1("select count(*) n from _r737469_bak")["n"])
r=db.q1("select id,name,path,question_count,answer_count,parse_msg from resources where id=737469")
print(tuple(r))
