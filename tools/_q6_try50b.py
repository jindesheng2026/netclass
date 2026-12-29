import os, sys, re, json, sqlite3, collections, random, csv
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
plan = json.load(open(r"data\_q6_plan.json", encoding="utf-8"))
subj = {}
for r in c.execute("SELECT id, subject, name FROM resources"):
    subj[r["id"]] = (r["subject"] or "", r["name"] or "")

TIP = re.compile(r"题型\s*[一二三四五六七八九十]+")
LEFT_TAIL = ("压轴", "专题", "考点")

ok, fixes = [], 0
for p in plan:
    s = subj.get(p["rid"], ("", ""))[0]
    if s in ("语文", "英语"): continue
    a = c.execute("SELECT analysis FROM questions WHERE id=?", (p["id"],)).fetchone()["analysis"]
    q = p["cut"]
    # 切点前若残留「压轴」等章节词，把切点左移，避免留下孤立词
    head = a[max(0, q-8):q]
    for t in LEFT_TAIL:
        m = re.search(t + r"\s*$", head)
        if m:
            q = max(0, q-8) + m.start()
            fixes += 1
            break
    if len(a) - q < 100: continue
    p["cut"] = q
    ok.append(p)
print("修正「压轴」类残留 %d 处；可用 %d 题" % (fixes, len(ok)))
json.dump(ok, open(r"data\_q6_plan_ok2.json", "w", encoding="utf-8"), ensure_ascii=False)

rids = list(dict.fromkeys(p["rid"] for p in ok))
random.seed(17)
sel = set(random.sample(rids, min(50, len(rids))))
rows, done = [], set()
for p in ok:
    if p["rid"] not in sel or p["id"] in done: continue
    done.add(p["id"])
    a = c.execute("SELECT analysis FROM questions WHERE id=?", (p["id"],)).fetchone()["analysis"]
    rows.append({
        "qid": p["id"], "rid": p["rid"], "seq": p["seq"],
        "卷名": subj[p["rid"]][1][:40], "学科": subj[p["rid"]][0],
        "原字数": len(a), "切点": p["cut"], "留字数": len(a) - p["cut"],
        "依据": p["why"],
        "尾巴": a[max(0, p["cut"]-70):p["cut"]].replace("\n", " ⏎ "),
        "切头": a[p["cut"]:p["cut"]+110].replace("\n", " ⏎ "),
    })
out = r"data/export/解析混入后续题_试跑50卷_20261208.csv"
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    csv.DictWriter(f, fieldnames=list(rows[0].keys())).writeheader()
    csv.DictWriter(f, fieldnames=list(rows[0].keys())).writerows(rows)
print("50 卷 → %d 题，清单 %s" % (len(rows), out))
bad = [r for r in rows if re.search(r"(压轴|专题|考点)\s*⏎\s*$", r["尾巴"])]
print("仍有孤立词残留:", len(bad))
for r in rows[6:16]:
    print("--- #%s %s seq=%s  %d→%d" % (r["qid"], r["卷名"][:16], r["seq"], r["原字数"], r["留字数"]))
    print("    尾巴:", r["尾巴"][-64:])
    print("    切头:", r["切头"][:96])
c.close()
