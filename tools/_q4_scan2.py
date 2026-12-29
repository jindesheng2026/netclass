import os, sys, re, json, sqlite3
os.chdir(r"E:\jin\netclass")
conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
rows = conn.execute("SELECT id, resource_id, stem, answer, analysis, pickable FROM questions").fetchall()

# A 收紧：cases 的上下括号 ì / î 必须成对（拼音只会出 í，不会出 ì î）
A2, B2 = [], []
for q in rows:
    s = q["stem"] or ""
    if "ì" in s and "î" in s:
        A2.append(q["id"])
print("A 精确（ì+î 成对）:", len(A2), "在池", sum(1 for i in A2 if conn.execute("SELECT pickable FROM questions WHERE id=?", (i,)).fetchone()[0]))

d = json.load(open(r"data/_q4_scan.json", encoding="utf-8"))
B = d["mix"]
print("\nB 抽样 20 条判稳:")
ok = 0
for qid in B[:20]:
    q = conn.execute("SELECT resource_id, stem, answer, analysis FROM questions WHERE id=?", (qid,)).fetchone()
    rn = conn.execute("SELECT name FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    a = (q["analysis"] or "")
    m = re.search(r"题型[一二三四五六七八九十]+[^\n]{0,20}", a)
    seg = a[m.start():m.start()+90].replace("\n"," / ") if m else ""
    print("#%s [%s] 解析中「%s」" % (qid, (rn[0] if rn else "")[:18], seg))
conn.close()
