import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
QM = re.compile(r"【IMG:[^】]+】")
A = re.compile(r"＝\s*[0-9]+(?:\.[0-9]+)?\s*°")
B = re.compile(r"[（(]\s*[0-9]+(?:\.[0-9]+)?\s*[）)]")
hits = []
n = 0
for qid, rid, qt, stem, ans in cur.execute("select id,resource_id,qtype,stem,answer from questions where pickable=1 and has_answer=1 and qtype in ('fill','solve')"):
    n += 1
    s = QM.sub(" ", stem or "")
    if A.search(s) or B.search(s):
        hits.append((qid, rid, qt, (ans or "").strip(), (A.search(s) or B.search(s)).group(0), s[:100]))
print("scanned", n, "hits", len(hits))
for h in hits[:30]:
    print("-" * 30)
    print(h[0], "rid", h[1], h[2], "ans=", repr(h[3]), "frag=", repr(h[4]))
    print(h[5])
