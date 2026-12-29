"""全库行内多余空格清理：stem / answer / analysis / options。
只压连续空格（含全角空格），不动换行、不动【IMG:】标记、不动单个空格。
用法: python tools/squeeze_spaces.py [--apply]
"""
import sqlite3, os, re, sys, csv, datetime
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
SP = "[ \u3000]"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

def squeeze(s):
    """连续空格压成一个。不删字、不并字：原文里空格可能正是表格列/分栏的分界，
    直接删会把两栏内容粘成一句（如「长江流域」+「评 质 三素」），压成单空格最安全。"""
    if not s or ("  " not in s and "\u3000\u3000" not in s):
        return s
    return re.sub(SP + r"{2,}", " ", s)

FIELDS = ["stem", "answer", "analysis", "options"]
hits = {f: [] for f in FIELDS}
rows = c.execute("select id, " + ", ".join(FIELDS) + " from questions").fetchall()
print("全库题 %d" % len(rows))
for r in rows:
    for f in FIELDS:
        v = r[f]
        nv = squeeze(v)
        if nv != v:
            hits[f].append((r["id"], v, nv))

for f in FIELDS:
    print("  %-9s 需清理 %d" % (f, len(hits[f])))
allids = set()
for f in FIELDS:
    allids.update(x[0] for x in hits[f])
print("涉及题 %d 条" % len(allids))
for qid, o, n in (hits["stem"][:4]):
    i = o.find("  ")
    print("  #%s  旧|%s|  新|%s|" % (qid, o[max(0, i - 25):i + 25].replace("\n", "⏎"),
                                     n[max(0, i - 25):i + 25].replace("\n", "⏎")))

if not APPLY:
    print("\n[dry-run] 加 --apply 写入")
    sys.exit()

ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
log = []
for f in FIELDS:
    for qid, o, n in hits[f]:
        c.execute("update questions set %s=? where id=?" % f, (n, qid))
        log.append([qid, "空格清理:%s" % f, (o or "")[:120], (n or "")[:120], 0, ts])
c.commit()
with open(os.path.join(ROOT, "data", "export", "题库体检_修复留档.csv"), "a", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(log)
print("已清理 %d 处" % len(log))
