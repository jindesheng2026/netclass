import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
QM = re.compile(r"【IMG:[^】]+】")
A = re.compile(r"＝\s*[0-9]+(?:\.[0-9]+)?\s*°")
n = 0; hits = []
for qid, rid, qt, stem, ans in cur.execute("select id,resource_id,qtype,stem,answer from questions where pickable=1 and qtype in ('fill','solve')"):
    n += 1
    s = QM.sub(" ", stem or "")
    for m in A.finditer(s):
        # 排除「∠A＝90°」「＝360°﹣2∠B」这类正常已知条件：只留“等号后数字紧跟度数、且该数字等于 answer”
        a = (ans or "").strip()
        num = re.sub(r"[^0-9.]", "", m.group(0))
        if a and num and num in a and len(a) <= 20:
            hits.append((qid, rid, qt, a, m.group(0), s[:90]))
            break
print("scanned", n, "hits", len(hits))
for h in hits[:25]:
    print("-" * 30)
    print(h[0], "rid", h[1], h[2], "ans=", repr(h[3]), "frag=", repr(h[4]))
    print(h[5])
