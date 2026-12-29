import os, sys, json, sqlite3, random
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
a = json.load(open(r"data\_ans_gap_A.json", encoding="utf-8"))
random.seed(11)
for x in random.sample(a, 5):
    q = c.execute("SELECT stem, answer, analysis FROM questions WHERE id=?", (x["id"],)).fetchone()
    print("=" * 24, "#%s  gap=%r" % (x["id"], x["gap"]))
    print("STEM:", (q["stem"] or "")[:300].replace("\n", " / "))
    print("ANS :", repr(q["answer"])[:300])
    print("ANA :", (q["analysis"] or "")[:900])
    print()
c.close()
