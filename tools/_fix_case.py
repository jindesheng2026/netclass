import os, json, datetime, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
bak = []
for qid in (1222551, 1238700):
    q = c.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()
    if q and q["answer"] != "h":
        bak.append({"qid": qid, "field": "answer", "old": q["answer"], "new": "h"})
if bak:
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    json.dump(bak, open(r"data\backup\答案大小写_%s.json" % ts, "w", encoding="utf-8"), ensure_ascii=False)
    with c:
        for r in bak:
            c.execute("UPDATE questions SET answer=? WHERE id=?", (r["new"], r["qid"]))
    print("改", len(bak), "条", [(r["qid"], r["old"]) for r in bak])
    print("备份 答案大小写_%s.json" % ts)
else:
    print("无需改")
