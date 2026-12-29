import os, sys, re, json, sqlite3, collections, random, csv
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
plan = json.load(open(r"data\_q6_plan.json", encoding="utf-8"))
print("原计划", len(plan))

subj = {}
for r in c.execute("SELECT id, subject, name FROM resources"):
    subj[r["id"]] = (r["subject"] or "", r["name"] or "")

ok, skip_subj, skip_short = [], 0, 0
for p in plan:
    s = subj.get(p["rid"], ("", ""))[0]
    if s in ("语文", "英语"):
        skip_subj += 1; continue
    a = c.execute("SELECT analysis FROM questions WHERE id=?", (p["id"],)).fetchone()["analysis"]
    if len(a) - p["cut"] < 100:
        skip_short += 1; continue
    ok.append(p)
print("排除语文/英语 %d，切后不足100字 %d，可用 %d" % (skip_subj, skip_short, len(ok)))
json.dump(ok, open(r"data\_q6_plan_ok.json", "w", encoding="utf-8"), ensure_ascii=False)

rids = list(dict.fromkeys(p["rid"] for p in ok))
print("涉及卷数", len(rids))
random.seed(17)
sel = set(random.sample(rids, min(50, len(rids))))
rows = []
done = set()
for p in ok:
    if p["rid"] not in sel: continue
    if p["id"] in done: continue
    done.add(p["id"])
    a = c.execute("SELECT analysis FROM questions WHERE id=?", (p["id"],)).fetchone()["analysis"]
    tail = a[p["cut"]:]
    rows.append({
        "qid": p["id"], "rid": p["rid"], "seq": p["seq"],
        "卷名": subj.get(p["rid"], ("", ""))[1][:40],
        "学科": subj.get(p["rid"], ("", ""))[0],
        "原解析字数": len(a),
        "切点": p["cut"],
        "切后保留字数": len(a) - p["cut"],
        "依据": p["why"],
        "保留的尾巴": a[max(0, p["cut"]-70):p["cut"]].replace("\n", " ⏎ "),
        "切掉的头部": a[p["cut"]:p["cut"]+110].replace("\n", " ⏎ "),
    })
out = r"data/export/解析混入后续题_试跑50卷_20261208.csv"
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print("清单:", out, "行数", len(rows))
print()
for r in rows[:10]:
    print("--- #%s [%s%s] seq=%s  原%d字→留%d字" % (r["qid"], r["学科"], r["卷名"][:14], r["seq"], r["原解析字数"], r["切后保留字数"]))
    print("    尾巴:", r["保留的尾巴"][-70:])
    print("    切头:", r["切掉的头部"][:100])
c.close()
