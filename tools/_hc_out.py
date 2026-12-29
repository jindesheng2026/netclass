import json, csv, sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
d = json.load(open(r"E:\jin\netclass\data\_stem_headcut.json", encoding="utf-8"))
rebuild = {1873350,1877841,1878241,1881939,1889637,1927527,1927775}
rows = []
for x in d:
    q = c.execute("SELECT id, resource_id, seq, stem, answer FROM questions WHERE id=?", (x["qid"],)).fetchone()
    rows.append({"题id": q["id"], "卷id": q["resource_id"], "seq": q["seq"], "学科": x["subj"],
                 "处置": "回 PDF 重建" if q["id"] in rebuild else "补右括号/统一全角",
                 "修前": (x["stem"] or "").replace("\n", " ")[:70],
                 "修后": (q["stem"] or "").replace("\n", " ")[:80],
                 "答案": (q["answer"] or "")[:24]})
p = r"E:\jin\netclass\data\export\题干断头_处置清单.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows), "->", p)
