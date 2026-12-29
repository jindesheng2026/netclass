# -*- coding: utf-8 -*-
import csv, glob, os, sqlite3, collections, re
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
cs = [x for x in glob.glob(os.path.join(EXP, "outside_keep_del_20*.csv")) if "bak" not in x]
rows = list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))
ASK = re.compile(r"证|求|计算|化简|解方程|判断|说明|比较|多少|几|什么|怎样|如何|请|把|将|画|填|选|找|函数|不等式|因式|证明|分解|列式")
def flat(s): return re.sub(r"[\s　]", "", s or "")

stat = collections.Counter(); detail = collections.defaultdict(lambda: collections.Counter())
for r in rows:
    d = con.execute("SELECT qtype,stem,answer,analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
    if not d: continue
    qtype, st, an, al = d
    tag = r["reason"].split(" | ")[0]
    f = flat(st)
    has_ask = bool(ASK.search(st))
    noans = not (an or "").strip(); noanl = not (al or "").strip()
    # 题干质量分层
    if len(f) < 8: q = "残片<8字"
    elif not has_ask and len(f) < 25: q = "材料/罗列"
    elif noans and noanl: q = "缺答案缺解析"
    elif noans: q = "缺答案(有解析)"
    elif noanl: q = "缺解析(有答案)"
    else: q = "其他"
    stat[tag] += 1
    detail[tag][q] += 1

for tag in stat:
    print(f"\n{tag}  {stat[tag]}")
    for q, n in detail[tag].most_common(): print(f"    {q}: {n}")
con.close()
