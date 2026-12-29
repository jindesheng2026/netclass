import os, sys, json, sqlite3
os.chdir(r"E:\jin\netclass")
conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
d = json.load(open(r"data/_q4_scan.json", encoding="utf-8"))
for name, key in (("A 花括号残渣", "brace"), ("B 解析混题型", "mix"), ("C 答案小问题干无", "ansa")):
    print("#" * 8, name)
    for qid in d[key][:4]:
        q = conn.execute("SELECT stem, answer, analysis FROM questions WHERE id=?", (qid,)).fetchone()
        print("--- #%s" % qid)
        print("STEM:", (q["stem"] or "")[:260].replace("\n", " / "))
        print("ANS :", (q["answer"] or "")[:160].replace("\n", " / "))
        print("ANA :", (q["analysis"] or "")[:260].replace("\n", " / "))
    print()
conn.close()
