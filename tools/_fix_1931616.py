import os, json, datetime, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT id, answer, analysis FROM questions WHERE id=1931616").fetchone()
print("旧 answer:", repr(q["answer"]))
bak = [{"qid": q["id"], "field": "answer", "old": q["answer"], "new": "8"}]
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
json.dump(bak, open(r"data\backup\答案修正_%s.json" % ts, "w", encoding="utf-8"), ensure_ascii=False)
with c:
    c.execute("UPDATE questions SET answer='8', has_answer=1 WHERE id=1931616")
print("新 answer:", c.execute("SELECT answer, has_answer FROM questions WHERE id=1931616").fetchone()[:])
print("备份 答案修正_%s.json" % ts)
