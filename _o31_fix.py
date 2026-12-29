import sqlite3, re, datetime
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
UNIT = r"(?:°|度|cm|mm|km|m|元|人|个|天|小时|分钟|千克|克|吨|米|倍|%|％)"
IDS = [1730902,1730907,1749240,1749245,1948043,1734949,1753165,1763584,1729685,1730095,1764263,1948042,2143479,1875607]
ts = datetime.datetime.now().isoformat(" ", "seconds")
done = []
for qid in IDS:
    row = cur.execute("select stem,answer from questions where id=?", (qid,)).fetchone()
    if not row:
        print("gone", qid); continue
    stem, ans = row
    m0 = re.match(r"^([0-9]+(?:\.[0-9]+)?)", (ans or "").strip())
    if not m0:
        print("ans not num", qid, ans); continue
    num = m0.group(1)
    m = re.search(r"＝(\s*)" + re.escape(num) + r"(\s*)(" + UNIT + r"?)(\s*)([．。\.]?)\s*$", stem, re.M)
    if not m:
        print("no match", qid); continue
    ns = stem[:m.start()] + "＝\u3000" + m.group(3) + m.group(5) + stem[m.end():]
    cur.execute("insert into _o26_bak values(?,?,?,?,?)", (qid, "stem", stem, ns, ts))
    cur.execute("update questions set stem=? where id=?", (ns, qid))
    done.append(qid)
c.commit()
print("fixed", len(done), done)
resid = []
for qid, ans, stem in cur.execute("select id,answer,stem from questions where pickable=1 and has_answer=1 and qtype='fill'"):
    n = re.match(r"^([0-9]+(?:\.[0-9]+)?)", (ans or "").strip())
    if not n: continue
    if re.search(r"＝\s*" + re.escape(n.group(1)) + r"\s*" + UNIT + r"?\s*[．。\.]?\s*$", stem, re.M):
        resid.append(qid)
print("resid now", len(resid), resid)
