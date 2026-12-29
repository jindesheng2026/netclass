import os, sys, re, json, sqlite3, collections, random
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
ids = json.load(open(r"data\_q4_scan.json", encoding="utf-8"))["mix"]
print("B 类题数:", len(ids))
rows = [dict(c.execute("SELECT id, resource_id, seq, analysis FROM questions WHERE id=?", (i,)).fetchone()) for i in ids]
rids = collections.Counter(r["resource_id"] for r in rows)
print("涉及卷数:", len(rids), "题数最多前 5:", rids.most_common(5))

TIP = re.compile(r"题型\s*[一二三四五六七八九十]+")
NUM = re.compile(r"\d{1,3}\s*[．.、]")

def cutpoint(ana, seq):
    """返回 (切点, 依据) ；找不到返回 (None, None)"""
    for m in TIP.finditer(ana):
        s = m.start()
        rest = ana[s:s+160]
        nm = NUM.search(rest)
        if not nm: continue
        # 题号必须靠近标题（80 字内）
        if nm.start() > 80: continue
        after = rest[nm.end():]
        numv = int(re.match(r"\d{1,3}", rest[nm.start():]).group(0))
        # 排除模板：题号后紧跟的很短且以冒号结尾
        first_line = after.split("\n")[0].strip()
        if len(first_line) < 12 and first_line.endswith(("：", ":")): continue
        # 题号与本题号不连续
        if numv == seq: continue
        return s, "题型标题@%d，后接题号 %d（本题 seq=%s）" % (s, numv, seq)
    return None, None

plan = []
for r in rows:
    p, why = cutpoint(r["analysis"] or "", r["seq"])
    if p:
        plan.append((r["id"], r["resource_id"], r["seq"], p, why))
print("可定位切点:", len(plan), "/", len(rows))
json.dump([{"id": x[0], "rid": x[1], "seq": x[2], "cut": x[3], "why": x[4]} for x in plan],
          open(r"data\_q6_plan.json", "w", encoding="utf-8"), ensure_ascii=False)
print()
random.seed(9)
sample = random.sample(plan, 12)
for qid, rid, seq, p, why in sample:
    a = c.execute("SELECT analysis FROM questions WHERE id=?", (qid,)).fetchone()["analysis"]
    print("--- #%s rid=%s seq=%s  %s" % (qid, rid, seq, why))
    print("    保留尾部:", repr(a[max(0,p-46):p]))
    print("    切掉开头:", repr(a[p:p+90]))
    print()
c.close()
