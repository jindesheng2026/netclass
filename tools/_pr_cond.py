import sys, os, sqlite3, csv
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
cond = pick_rules.cond("questions", "r.subject")
print("cond 含 cond_bad:", "cond_bad" in cond)
print("cond 含 '如图':", "如图" in cond)
print("cond 长度", len(cond))
c = sqlite3.connect(r"data/app.db")
rows = list(csv.DictReader(open(r"data/export/如图悬空_分级清单.csv", encoding="utf-8-sig")))
ids = [int(r["题id"]) for r in rows if r["依赖"]=="强"]
q = "SELECT COUNT(*) FROM questions WHERE pickable=1 AND cond_bad=1 AND id IN (%s)" % ",".join("?"*len(ids))
print("强依赖且 pickable=1 中 cond_bad=1 的:", c.execute(q, ids).fetchone()[0])
sql = ("SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id "
       "WHERE q.pickable=1 AND (q.stem LIKE '%如图%' OR q.stem LIKE '%下图%' OR q.answer LIKE '%如图%') "
       "AND q.stem NOT LIKE '%【IMG:%' AND (q.images IS NULL OR q.images='' OR q.images='[]')")
print("SQL 口径（如图无图标记且 images 空）现在 pickable=1 的:", c.execute(sql).fetchone()[0])
