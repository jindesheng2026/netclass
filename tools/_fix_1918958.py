import os, json, datetime, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT id, stem, analysis FROM questions WHERE id=1918958").fetchone()
print("旧 stem 尾:", repr(q["stem"][-60:]))
stem = ("已知蓄电池的电压为定值，使用某蓄电池时，且电路中只有一个电阻，通过的电流 I（单位：A）\n"
        "与电阻 R 的阻值（单位：Ω）是反比例函数关系，它的图象如图所示，则当电阻为 6Ω 时，电流为______A．\n"
        "【IMG:p736355_p11_2.png】")
ana = ("本题考查了反比例函数的图象和性质，求出反比例函数解析式是解题关键．设该反比例函数解析式为 "
       "I = k/R (k ≠ 0)，根据当 I = 3 时，R = 4，可得该反比例函数解析式为 I = 12/R，再把 R = 6 代入，即可求出电流．\n"
       "解：设该反比例函数解析式为 I = k/R (k ≠ 0)，由题意得：\n"
       "3 = k/4，\n"
       "解得：k = 12，\n"
       "∴该反比例函数解析式为 I = 12/R，\n"
       "当 R = 6 时，I = 12/6 = 2(A)．")
bak = [{"qid":1918958,"field":"answer","old":q["answer"] if "answer" in q.keys() else "k","new":"2"},
       {"qid":1918958,"field":"stem","old":q["stem"],"new":stem},
       {"qid":1918958,"field":"analysis","old":q["analysis"],"new":ana}]
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
json.dump(bak, open(r"data\backup\答案与题干修正2_%s.json" % ts, "w", encoding="utf-8"), ensure_ascii=False)
with c:
    c.execute("UPDATE questions SET answer='2', has_answer=1, stem=?, analysis=? WHERE id=1918958", (stem, ana))
r = c.execute("SELECT answer, has_answer, length(stem), length(analysis) FROM questions WHERE id=1918958").fetchone()
print("新:", r[:])
print("备份 答案与题干修正2_%s.json" % ts)
