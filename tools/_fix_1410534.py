import os, json, datetime, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT id, answer, images FROM questions WHERE id=1410534").fetchone()
old = q["answer"]
new = old.rstrip() + "\n【IMG:p47649_012.jpeg】"
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
json.dump([{"qid": 1410534, "field": "answer", "old": old, "new": new}],
          open(r"data\backup\答案补图_%s.json" % ts, "w", encoding="utf-8"), ensure_ascii=False)
with c:
    c.execute("UPDATE questions SET answer=? WHERE id=1410534", (new,))
print(repr(c.execute("SELECT answer FROM questions WHERE id=1410534").fetchone()[0]))
print("备份 答案补图_%s.json" % ts)
print("图存在", os.path.exists(r"E:\jin\netclass\data\media\47649\p47649_012.jpeg"))
