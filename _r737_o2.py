import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
r=db.q1("select id,name,question_count,answer_count,parse_msg from resources where id=737469")
print(list(r.values()))
print("pickable", db.q1("select count(*) n from questions where resource_id=737469 and pickable=1")["n"])
print("has_answer", db.q1("select count(*) n from questions where resource_id=737469 and pickable=1 and has_answer=1")["n"])
