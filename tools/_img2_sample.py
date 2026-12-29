import os, sys, re, random, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
ids = [r[0] for r in c.execute("SELECT id FROM questions WHERE images IS NOT NULL AND images<>'' AND images<>'[]' ORDER BY RANDOM() LIMIT 300").fetchall()]
tot = wide = fig = inline = 0
examples = []
with A.app.test_request_context("/"):
    for qid in ids:
        q = c.execute("SELECT stem, resource_id FROM questions WHERE id=?", (qid,)).fetchone()
        h = A.render_q(q["stem"] or "", q["resource_id"])
        for m in re.finditer(r'style="([^"]*)"', h):
            s = m.group(1); tot += 1
            if "display:block" in s: wide += 1; examples.append((qid, "撑满"))
            elif "max-height:min" in s or "max-height:2" in s: fig += 1
            elif "em" in s: inline += 1
print("随机 300 题：图 %d 张 → 撑满 %d (%.1f%%) / 插图档 %d / 行内 %d"
      % (tot, wide, 100.0 * wide / max(1, tot), fig, inline))
