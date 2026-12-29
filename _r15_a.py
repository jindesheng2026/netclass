import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
r=db.q1("select id,name,ext,size,parse_status,question_count,answer_count,text_len,category from resources where id=739072")
print(r)
