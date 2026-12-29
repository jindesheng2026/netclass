# -*- coding: utf-8 -*-
"""[2] 把判为纯答案文件的卷标 notpaper，并清掉其残题。（默认 dry，--write 落库）"""
import sqlite3, sys, os, csv, json, time
sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"E:\jin\netclass")
WRITE = "--write" in sys.argv
c = sqlite3.connect(r"data\app.db", timeout=30)
c.row_factory = sqlite3.Row

rows = [r for r in csv.DictReader(open(r"data\export\答案卷_判定.csv", encoding="utf-8-sig"))
        if r["verdict"] == "answerfile"]
print("判为纯答案文件:", len(rows))
qs = []
for r in rows:
    for q in c.execute("SELECT id,resource_id,seq,substr(stem,1,50) s,has_answer,pickable FROM questions WHERE resource_id=?",
                       (int(r["rid"]),)):
        qs.append(dict(q))
print("这些卷里的残题:", len(qs))
for x in qs[:8]:
    print("  ", x["resource_id"], x["seq"], x["has_answer"], x["pickable"], (x["s"] or "").replace("\n", " ")[:44])

if not WRITE:
    print("(dry)")
    sys.exit()

bak = r"data\backup\答案文件判非试卷_%s.json" % time.strftime("%Y%m%d_%H%M%S")
json.dump({"vols": [r["rid"] for r in rows], "killed": qs}, open(bak, "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("备份:", bak)

c.execute("BEGIN")
for r in rows:
    c.execute("UPDATE resources SET parse_status='notpaper', question_count=0, answer_count=0 WHERE id=?",
              (int(r["rid"]),))
for x in qs:
    c.execute("DELETE FROM questions WHERE id=?", (x["id"],))
    try:
        c.execute("DELETE FROM question_fp WHERE question_id=?", (x["id"],))
    except sqlite3.OperationalError:
        pass
c.commit()
print("写完。")
print("notpaper:", c.execute("SELECT COUNT(*) FROM resources WHERE parse_status='notpaper'").fetchone()[0])
print("题总数:", c.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
