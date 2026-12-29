import os, re, sqlite3, collections, json
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
RE_START = re.compile(r"^（\s*[（]?(\d{2}-\d{2}|20\d\d)")
rows = []; vols = set(); subj = collections.Counter()
for q in c.execute("SELECT q.id, q.resource_id, q.stem, r.subject FROM questions q JOIN resources r ON r.id=q.resource_id"):
    s = (q["stem"] or "").lstrip()
    if not RE_START.match(s):
        continue
    head = s[:70]
    if "）" in head:
        continue
    rows.append({"qid": q["id"], "rid": q["resource_id"], "subj": q["subject"], "stem": s[:70]})
    vols.add(q["resource_id"]); subj[q["subject"]] += 1
print("题干以版本括号开头但 70 字内没闭合（疑中间整段丢失）:", len(rows), "题", len(vols), "卷")
print("科目", subj.most_common(6))
for r in rows[:10]:
    print("  q%d 卷%d %s | %r" % (r["qid"], r["rid"], r["subj"], r["stem"][:60]))
json.dump(rows, open(r"data\_stem_headcut.json", "w", encoding="utf-8"), ensure_ascii=False)
