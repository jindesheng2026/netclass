# -*- coding: utf-8 -*-
"""估计新判据影响面：抽 5000 道带图题，数命中「汉字夹着的近方小图」"""
import sys, re, sqlite3, random, struct, os
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
import app
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
ids = [r[0] for r in c.execute("select id from questions where stem like '%【IMG:%' and pickable=1")]
random.seed(9); sample = random.sample(ids, min(5000, len(ids)))
print("带图题总 %d，抽样 %d" % (len(ids), len(sample)))
def px(rid, fn):
    p = os.path.join(r"E:\jin\netclass\data\media", str(rid), fn)
    try:
        h = open(p, "rb").read(26)
        if h[:8] != b"\x89PNG\r\n\x1a\n": return 0, 0
        return struct.unpack(">I", h[16:20])[0], struct.unpack(">I", h[20:24])[0]
    except Exception:
        return 0, 0
hit = tot = hitq = 0
for qid in sample:
    q = c.execute("select stem,resource_id from questions where id=?", (qid,)).fetchone()
    s = q["stem"] or ""; rid = q["resource_id"]; any_hit = False
    ms = list(app.IMG_RE.finditer(s))
    for i, m in enumerate(ms):
        tot += 1
        before = re.sub(r'\s+$', '', s[:m.start()])[-1:]
        after = re.sub(r'^\s+', '', s[m.end():])[:1]
        if not (re.match(r'[\u4e00-\u9fff]', before or '') and re.match(r'[\u4e00-\u9fff]', after or '')):
            continue
        fn = m.group(1) if m.groups() else m.group(0)
        w, h = px(rid, fn)
        if 0 < w <= 320 and 0 < h <= 320 and 0.6 <= h / float(w) <= 1.7:
            hit += 1; any_hit = True
    if any_hit: hitq += 1
print("抽样内图对象 %d，命中新判据 %d 个（%.1f%%），受影响题 %d 道（%.1f%%）" % (tot, hit, 100.0*hit/max(tot,1), hitq, 100.0*hitq/len(sample)))
