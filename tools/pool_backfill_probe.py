# -*- coding: utf-8 -*-
"""池外存量体检：对「有答案 / 选项文本正常 / 无活跃 flag」却 pickable=0 的题跑一遍 qa 门禁，
估算有多少其实可以入池。只读，不写库。
用法：python tools/pool_backfill_probe.py [--limit N] [--apply]
  --apply 只把「零 flag」的题放回池（pickable=1），带 keep/gate 标记的不动。
"""
import sys, os, sqlite3, csv, datetime, time

sys.path.insert(0, r"E:\jin\netclass")
import qa

DB = r"E:\jin\netclass\data\app.db"
LIMIT = None
for i, a in enumerate(sys.argv):
    if a == "--limit":
        LIMIT = int(sys.argv[i + 1])
APPLY = "--apply" in sys.argv

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
con.row_factory = sqlite3.Row

BASE = """from questions q where q.pickable=0 and q.has_answer=1 and q.opts_bad=0 and q.txt_bad=0
 and not exists(select 1 from quality_flags f where f.qid=q.id and f.active=1)"""
sql = """select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
 q.has_answer,q.pickable """ + BASE + (" limit %d" % LIMIT if LIMIT else "")

rows = con.execute(sql).fetchall()
print("候选", len(rows), flush=True)

from collections import Counter
c = Counter()
out = []
t0 = time.time()
for k, r in enumerate(rows):
    q = dict(r)
    try:
        flags = qa.check_q(q)
    except Exception as e:
        c["ERR"] += 1
        continue
    names = [f[0] for f in flags]
    block = [n for n in names if n in qa.GATE_BLOCK]
    keep = [n for n in names if n in qa.GATE_KEEP]
    other = [n for n in names if n not in qa.GATE_BLOCK and n not in qa.GATE_KEEP]
    if block:
        verdict = "BLOCK"
        c["BLOCK_" + block[0]] += 1
    elif keep or other:
        verdict = "KEEP"
        c["KEEP_" + (keep or other)[0]] += 1
    else:
        verdict = "CLEAN"
        c["CLEAN"] += 1
    out.append((q["id"], q["resource_id"], verdict, "/".join(names)))
    if (k + 1) % 20000 == 0:
        print("  ", k + 1, "%.0fs" % (time.time() - t0), dict(c.most_common(6)), flush=True)

print("--- 结论", flush=True)
for k2, v in c.most_common(16):
    print("  %-28s %6d" % (k2, v), flush=True)
print("CLEAN 可入池", c["CLEAN"], "KEEP 可入池带标记", sum(v for k2, v in c.items() if k2.startswith("KEEP_")),
      "BLOCK 不可入池", sum(v for k2, v in c.items() if k2.startswith("BLOCK_")), flush=True)

os.makedirs(r"E:\jin\netclass\data\export", exist_ok=True)
f = r"E:\jin\netclass\data\export\pool_backfill_%s.csv" % datetime.datetime.now().strftime("%Y%m%d_%H%M")
with open(f, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "verdict", "flags"])
    w.writerows(out)
print("清单", f, flush=True)

if APPLY:
    clean = [x[0] for x in out if x[2] == "CLEAN"]
    keep = [x[0] for x in out if x[2] == "KEEP"]
    now = datetime.datetime.now().isoformat(timespec="seconds")
    n = 0
    for i in range(0, len(clean), 500):
        chunk = clean[i:i + 500]
        n += con.execute("update questions set pickable=1 where id in (%s)" % ",".join("?" * len(chunk)), chunk).rowcount
    con.commit()
    print("APPLY 放回池", n, "（KEEP", len(keep), "留待人工/带标记处置）", flush=True)
    q1 = lambda s: con.execute(s).fetchone()[0]
    print("在池", q1("select sum(pickable) from questions"),
          "| 在池带flag", q1("""select count(*) from quality_flags f join questions q on q.id=f.qid
           where f.active=1 and q.pickable=1"""), flush=True)
con.close()