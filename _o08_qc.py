import sys, os, json
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app, qa
row = app.db.q1("select * from questions where id=?", (1721028,))
d = dict(row)
print("QTYPE", d["qtype"], "has_answer", d["has_answer"], "opts_bad", d["opts_bad"], "txt_bad", d["txt_bad"], "txt_reason", d["txt_reason"])
res = qa.check_q(d)
print("check_q ->")
print(json.dumps(res, ensure_ascii=False, indent=1)[:2000])
