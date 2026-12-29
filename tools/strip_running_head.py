"""题干中间混进卷眉（「初一数学」「初二数学」…）的清理。
这类是 PDF 分栏页眉掉进正文，留着会让题干读成「…固定在墙上初一数学②…」。
只删这个片段，不动别处。用法: python tools/strip_running_head.py [--apply]
"""
import sqlite3, re, os, sys, csv, datetime
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
# 最窄判据：卷眉后面紧跟①②③…编号，或紧跟在「试卷/试题」之后。
# 像「2022年新高一数学暑假精品课」「七年级数学上册/实验教材」里的都是正文，绝不能动
# （第一版正则太宽，误伤 300+ 条；第二版仍会碰整页卷头，故再收窄）。
RX = re.compile(r"(?:初一|初二|初三|七年级|八年级|九年级)数学\s*(?=[①②③④⑤⑥⑦⑧⑨])")
RX2 = re.compile(r"(?m)^\s*(?:初一|初二|初三|七年级|八年级|九年级|高一|高二|高三)数学(?:试卷|试题)\s*$")
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = c.execute("select id, stem, resource_id from questions where pickable=1 and stem like '%数学%'").fetchall()
hit = []
for r in rows:
    s = r["stem"] or ""
    if not (RX.search(s) or RX2.search(s)):
        continue
    if re.match(r"^\s*(?:初一|初二|初三|七年级|八年级|九年级|高一|高二|高三)数学", s):
        continue
    new = RX2.sub("", s)
    new = RX.sub("", new)
    if new != s:
        hit.append((r, s, new))
print("命中 %d 条" % len(hit))
for r, o, n in hit[:8]:
    m = RX.search(o) or RX2.search(o)
    print("  #%s ...%s..." % (r["id"], o[max(0, m.start() - 30):m.end() + 25].replace("\n", "⏎")))
    print("      → ...%s..." % n[max(0, m.start() - 30):m.start() + 25].replace("\n", "⏎"))
if not APPLY:
    print("[dry-run] 加 --apply")
    raise SystemExit
ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
log = []
for r, o, n in hit:
    c.execute("update questions set stem=? where id=?", (n, r["id"]))
    log.append([r["id"], "删题干卷眉", o[:200], n[:200], 0, ts])
c.commit()
with open(os.path.join(ROOT, "data", "export", "题库体检_修复留档.csv"), "a", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(log)
print("已清 %d 条" % len(log))
