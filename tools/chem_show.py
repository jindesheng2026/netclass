import os, sys, json
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import db
rid = int(sys.argv[1])
r = db.q1("select * from resources where id=?", (rid,))
print(r["name"], r["parse_status"], r["question_count"], r["answer_count"], r["quality"])
for q in db.qall("select * from questions where resource_id=? order by seq", (rid,)):
    opts = json.loads(q["options"] or "[]")
    print("%2d [%s] ans=%s | %s" % (q["seq"], q["qtype"], (q["answer"] or "")[:36].replace("\n", " "),
                                    (q["stem"] or "")[:64].replace("\n", " ")))
