# -*- coding: utf-8 -*-
"""解析字段第 3 步：删掉搬不到源的 319 条图标记（只删标记本体，解析文字全留）
用法：python tools\_ana_fix2.py [--write]
"""
import os, re, sys, json, sqlite3, csv
from datetime import datetime

os.chdir(r"E:\jin\netclass")
WRITE = "--write" in sys.argv
J = json.load(open(r"data/_ana_imgchk2.json", encoding="utf-8"))

# 哪些 (rid, fn) 是无源
pairs = {(str(m['rid']), m['fn']) for m in J['miss'] if m['field'] == 'analysis'}
dirs = {}
def files_of(rid):
    if rid not in dirs:
        d = os.path.join("data/media", str(rid))
        dirs[rid] = set(os.listdir(d)) if os.path.isdir(d) else set()
    return dirs[rid]

def sourced(rid, fn):
    root = os.path.splitext(fn)[0]
    if fn in files_of(rid):
        return True
    return root + '.png' in files_of(rid)

dead = {(r, f) for r, f in pairs if not sourced(r, f)}
print('仍缺图的组合', len(dead))
dead_fn = {}
for r, f in dead:
    dead_fn.setdefault(r, set()).add(f)

conn = sqlite3.connect(r"data/app.db", timeout=90)
rows = []
for rid, fns in dead_fn.items():
    for r in conn.execute("SELECT id, analysis FROM questions WHERE resource_id=? AND analysis LIKE '%【IMG%'", (rid,)):
        qid, old = r[0], r[1] or ""
        new = old
        for fn in fns:
            if fn in new:
                new = re.sub(r"【IMG:%s】[ \t]*" % re.escape(fn), "", new)
        if new != old:
            rows.append((qid, rid, old, new))
print('要改的题', len(rows))

if WRITE and rows:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    bp = r"data\backup\解析图删无源_%s.json" % ts
    os.makedirs("data/backup", exist_ok=True)
    json.dump([{"qid": a, "rid": b, "old": c, "new": d} for a, b, c, d in rows],
              open(bp, "w", encoding="utf-8"), ensure_ascii=False)
    conn.execute("BEGIN")
    for qid, rid, old, new in rows:
        conn.execute("UPDATE questions SET analysis=? WHERE id=?", (new, qid))
    conn.commit()
    ok = sum(1 for qid, rid, old, new in rows
             if (conn.execute("SELECT analysis FROM questions WHERE id=?", (qid,)).fetchone()[0] or "") == new)
    print("落库复核 %d / %d  备份 %s" % (ok, len(rows), bp))
    with open(r"data\export\解析图删无源_明细.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["题目id", "试卷rid", "原解析", "修后解析"])
        for qid, rid, old, new in rows:
            w.writerow([qid, rid, old.replace("\n", " "), new.replace("\n", " ")])
