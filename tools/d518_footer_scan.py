# -*- coding: utf-8 -*-
import sqlite3, os, re, csv, sys, collections
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row

# 答题卡/卷头/页脚残文关键词（尾部独占行才命中）
TAIL_RE = [
    ("橡皮擦", re.compile(u"用橡皮擦干净|橡皮擦干净后")),
    ("选涂标号", re.compile(u"再选涂其他答案标号|选涂其他答案|答案标号")),
    ("试卷无效", re.compile(u"写在本试卷上无效|答在试卷上无效|写在答题卷上无效|本试卷上无效|试卷上无效")),
    ("2B铅笔", re.compile(u"2B铅笔|铅笔填涂|选择题答案用")),
    ("填涂", re.compile(u"填涂答题卡|涂黑填涂|答题卡上")),
    ("卷头标题", re.compile(u"年中考(?:第?[一二三四五六七八九十]+次)?模拟考试|模拟考试[（(].{2,8}卷[）)]")),
    ("姓名考号", re.compile(u"姓名\s*[:：]?\s*考号|准考证号|考场号|座位号")),
]

def tail_lines(stem):
    ls = [x.strip() for x in (stem or "").split("\n") if x.strip()]
    return ls[-3:]

hits = []
cnt = collections.Counter()
rid_filter = sys.argv[1] if len(sys.argv) > 1 else None

q = "SELECT id,resource_id,seq,qtype,stem,answer,analysis,options,pickable FROM questions WHERE pickable=1"
if rid_filter:
    q += " AND resource_id=?"
    rows = con.execute(q, (int(rid_filter),))
else:
    rows = con.execute(q)

for r in rows:
    tail = tail_lines(r["stem"])
    hit_kinds = []
    for name, rx in TAIL_RE:
        if any(rx.search(x) for x in tail):
            hit_kinds.append(name)
    if not hit_kinds:
        continue
    hits.append((r["id"], r["resource_id"], r["seq"], r["qtype"], hit_kinds,
                 (r["stem"] or "").replace("\n", " ")[:120],
                 (r["answer"] or "").replace("\n", " ")[:40]))
    for k in hit_kinds:
        cnt[k] += 1

print("候选题数:", len(hits))
print("--- 按关键词 ---")
for k, n in cnt.most_common():
    print("  %-10s %d" % (k, n))

# 导出台账
out = os.path.join(ROOT, "data", "export", "d518_footer_scan.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow([u"题ID", u"卷ID", u"seq", u"题型", u"残文类型", u"题干", u"答案"])
    for h in hits:
        w.writerow([h[0], h[1], h[2], h[3], "/".join(h[4]), h[5], h[6]])
print("台账:", out)

# 抽样 15 条
print("--- 抽样 ---")
for h in hits[:15]:
    print("  #%d rid=%s [%s] %s" % (h[0], h[1], "/".join(h[4]), h[5][:70]))
con.close()
