import os, sys, re, json, csv, sqlite3, random
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
P = re.compile(r"[（(]\s*(\d{1,2})\s*[)）]")
BADPREV = set("/√^−-+×÷.")

def gaps_of(ans):
    out = []
    for m in P.finditer(ans):
        j = m.start() - 1
        while j >= 0 and ans[j] in " \t\u3000":
            j -= 1
        prev = ans[j] if j >= 0 else "\n"
        if prev in BADPREV:
            continue
        tail = ans[m.end():m.end()+6]
        if not (tail == "" or tail[0] in " \t\u3000\n；;，,、"):
            continue
        if tail.strip() == "" or (tail.strip() and tail.strip()[0] in "（("):
            out.append(m.group(1))
    return out

def fill_one(ana, n):
    m = re.search(r"[（(]\s*%s\s*[)）]" % n, ana)
    if not m:
        return None, "解析里没有该小问编号"
    s = m.end()
    nxt = P.search(ana, s)
    seg = ana[s:nxt.start()] if nxt else ana[s:]
    cands = []
    for mm in re.finditer(r"故答案为?[:：]?\s*([^\n。；]+)", seg):
        cands.append(mm.group(1))
    if not cands:
        for line in seg.split("\n"):
            line = line.strip()
            mm = re.search(r"=[ ]?([^=\n]+)$", line)
            if mm and len(mm.group(1).strip()) <= 30:
                cands.append(mm.group(1))
    uniq = []
    for x in cands:
        x = re.sub(r"[．。；;]$", "", x.strip())
        if x and x not in uniq:
            uniq.append(x)
    if len(uniq) == 1:
        return uniq[0], seg.strip()[:180]
    return None, ("候选 %d 个: %s" % (len(uniq), " | ".join(uniq[:3]))) if uniq else "无结论句"

a = json.load(open(r"data\_ans_gap_A2.json", encoding="utf-8"))
random.seed(2026)
samp = random.sample(a, 200)
rows = []
for qid in samp:
    q = c.execute("SELECT stem, answer, analysis FROM questions WHERE id=?", (qid,)).fetchone()
    ans, ana = q["answer"] or "", q["analysis"] or ""
    for n in gaps_of(ans):
        val, why = fill_one(ana, n)
        rows.append({"qid": qid, "gap": n, "old": ans, "new_val": val or "", "note": why})
ok = sum(1 for r in rows if r["new_val"])
print("试跑 200 题，空小问共 %d 个；取到唯一结论 %d 个（%.1f%%）" % (len(rows), ok, 100.0*ok/max(1,len(rows))))
out = r"data/export/A类回填_试跑200_20261208.csv"
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["qid", "gap", "old", "new_val", "note"])
    w.writeheader(); w.writerows(rows)
print("清单:", out)
for r in rows[:14]:
    print("--- #%s (%s) => %r" % (r["qid"], r["gap"], r["new_val"]))
    print("    原答案:", (r["old"] or "").replace("\n", " / ")[:90])
    print("    依据:", (r["note"] or "").replace("\n", " / ")[:110])
c.close()
