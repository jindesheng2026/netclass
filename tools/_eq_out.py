import sqlite3, csv, io, os
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id qid, q.resource_id rid, r.name vol, q.seq, q.qtype,
                           q.stem, q.answer, q.pickable
                    FROM questions q JOIN resources r ON r.id=q.resource_id
                    WHERE q.txt_reason='公式整段切图' ORDER BY q.resource_id, q.seq""").fetchall()
p = r"E:\jin\netclass\data\export\公式整段切图_隔离清单.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["题ID", "卷ID", "卷名", "卷内序", "题型", "题干", "答案", "可抽"])
    for r in rows:
        w.writerow([r["qid"], r["rid"], r["vol"], r["seq"], r["qtype"], r["stem"], r["answer"], r["pickable"]])
print("写出", len(rows), "行 →", p, os.path.getsize(p), "字节")
