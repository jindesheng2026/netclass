import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
for r in db.qall("select id,name,question_count from resources where name like ? and name like ?",("%罗湖%","%期中%")):
    print(r["id"], r["question_count"], r["name"][:64])
