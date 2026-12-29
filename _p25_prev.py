import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
bad = json.load(open(r"E:\jin\netclass\data\_p24_bad.json", encoding="utf-8"))
ph = ",".join("?"*len(bad))
n_reason = c.execute(f"SELECT COUNT(*) FROM questions WHERE id IN ({ph}) AND COALESCE(txt_reason,'')<>''", bad).fetchone()[0]
n_optsbad = c.execute(f"SELECT COUNT(*) FROM questions WHERE id IN ({ph}) AND COALESCE(opts_bad,0)=1", bad).fetchone()[0]
print("已有 txt_reason:", n_reason, " 已 opts_bad:", n_optsbad)
# 看几条已有 reason
for r in c.execute(f"SELECT id,txt_reason FROM questions WHERE id IN ({ph}) AND COALESCE(txt_reason,'')<>'' LIMIT 5", bad):
    print(r)
