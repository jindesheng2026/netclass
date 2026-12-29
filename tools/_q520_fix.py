import os, sys, json, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
c.execute("PRAGMA journal_mode=WAL")
q = c.execute("SELECT id, answer FROM questions WHERE id=1778520").fetchone()
old = q["answer"]
print("旧:", repr(old))
new = "(1)见解析（填表数据见解析表格：抽检 40/80/120/160/200/240，次品频数 1/5/7/8/10/12，频率 0.025/0.063/0.058/0.050/0.050/0.050）\n(2)0.050\n(3)1053"
bak = r"data/backup/用户报1778520_%s.json" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
os.makedirs(r"data/backup", exist_ok=True)
json.dump([{"id": 1778520, "answer": old}], open(bak, "w", encoding="utf-8"), ensure_ascii=False)
print("备份:", bak)
c.execute("UPDATE questions SET answer=? WHERE id=1778520", (new,))
c.commit()
print("新:", repr(c.execute("SELECT answer FROM questions WHERE id=1778520").fetchone()[0]))
