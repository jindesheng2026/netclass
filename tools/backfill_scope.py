# -*- coding: utf-8 -*-
"""给 resources 补组卷范围字段：book_term（上/下）、chapter（章号）。

  python tools/backfill_scope.py           # 预览
  python tools/backfill_scope.py --run     # 写库
幂等：重复跑结果一致。留档 data/export/组卷范围回填_留档.csv（只记非空改动）。
"""
import os, re, sys, csv, sqlite3, collections

ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
LOG = os.path.join(ROOT, "data", "export", "组卷范围回填_留档.csv")

TERM_UP = re.compile(r"上册|上学期|（上）|\(上\)|[七八九]上")
TERM_DOWN = re.compile(r"下册|下学期|（下）|\(下\)|[七八九]下")
CH_ZHANG = re.compile(r"第\s*(\d{1,2})\s*章")
CH_UNIT = re.compile(r"第\s*(\d{1,2})\s*单元")
CH_DOT = re.compile(r"(?:^|[\s（(【\[])(\d{1,2})\.(\d{1,2})(?!\d)")


def term_of(s):
    if TERM_UP.search(s):
        return "上"
    if TERM_DOWN.search(s):
        return "下"
    return ""


def chapter_of(s):
    m = CH_ZHANG.search(s)
    if m:
        v = int(m.group(1))
    else:
        m = CH_UNIT.search(s)
        if m:
            v = int(m.group(1))
        else:
            m = CH_DOT.search(s)
            v = int(m.group(1)) if m else 0
    return v if 0 < v <= 40 else 0


def main():
    run = "--run" in sys.argv
    c = sqlite3.connect(DB, timeout=30)
    cols = [r[1] for r in c.execute("PRAGMA table_info(resources)")]
    if "book_term" not in cols:
        if run:
            c.execute("ALTER TABLE resources ADD COLUMN book_term TEXT DEFAULT ''")
            c.execute("ALTER TABLE resources ADD COLUMN chapter INTEGER DEFAULT 0")
            c.commit()
            print("已加列 book_term / chapter")
        else:
            print("[预览] 需加列 book_term / chapter")
            return
    rows = c.execute("select id,grade,subject,name,path,book_term,chapter from resources").fetchall()
    stat = collections.Counter()
    changes = []
    for rid, g, subj, name, path, old_t, old_c in rows:
        s = (name or "") + " " + (path or "")
        t = term_of(s)
        ch = chapter_of(s)
        stat["term:" + (t or "空")] += 1
        stat["ch:" + ("有" if ch else "空")] += 1
        if subj == "数学":
            stat["数学 term:" + (t or "空")] += 1
            stat["数学 ch:" + ("有" if ch else "空")] += 1
        if (t or "") != (old_t or "") or (ch or 0) != (old_c or 0):
            changes.append((rid, name or "", old_t or "", t, old_c or 0, ch))
    n = len(rows)
    print("resources %d 条，需改动 %d 条" % (n, len(changes)))
    for k in sorted(stat):
        print("  %-16s %d (%.1f%%)" % (k, stat[k], stat[k] * 100.0 / max(1, n)))
    if not run:
        print("\n（预览，未写库。加 --run 执行）")
        c.close()
        return
    for rid, name, ot, t, oc, ch in changes:
        c.execute("update resources set book_term=?, chapter=? where id=?", (t, ch, rid))
    c.commit()
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["resource_id", "试卷名", "原册次", "新册次", "原章号", "新章号"])
        for row in changes:
            w.writerow(row)
    print("已写库 %d 条，留档 %s" % (len(changes), LOG))
    # 章号分布校验
    print("\n数学章号分布:", sorted(collections.Counter(
        ch for rid, g, subj, nm, p, ot, oc in rows if subj == "数学"
        for ch in [chapter_of((nm or "") + " " + (p or ""))] if ch).items())[:15])
    c.close()


if __name__ == "__main__":
    main()
