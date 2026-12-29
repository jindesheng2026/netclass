import sys, re, sqlite3, random, struct, os
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
import app
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
ids = [r[0] for r in c.execute("select id from questions where stem like '%【IMG:%' and pickable=1")]
random.seed(31); out = []
for qid in random.sample(ids, 3000):
    q = c.execute("select stem,resource_id from questions where id=?", (qid,)).fetchone()
    s = q["stem"] or ""
    for m in app.IMG_RE.finditer(s):
        b = re.sub(r'\s+$', '', s[:m.start()])[-1:]; a = re.sub(r'^\s+', '', s[m.end():])[:1]
        if not (re.match(r'[\u4e00-\u9fff]', b or '') and re.match(r'[\u4e00-\u9fff]', a or '')): continue
        fn = m.group(1)
        p = os.path.join(r"E:\jin\netclass\data\media", str(q["resource_id"]), fn)
        try:
            h = open(p, "rb").read(26); w, ht = struct.unpack(">I", h[16:20])[0], struct.unpack(">I", h[20:24])[0]
        except Exception: continue
        if 0 < w <= 320 and 0 < ht <= 320 and 0.6 <= ht/float(w) <= 1.7:
            out.append((qid, q["resource_id"], fn, w, ht))
            break
    if len(out) >= 6: break
for x in out:
    print(x)
    print("   ", "E:\\jin\\netclass\\data\\media\\%s\\%s" % (x[1], x[2]))
