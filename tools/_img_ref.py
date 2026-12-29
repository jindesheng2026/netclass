# -*- coding: utf-8 -*-
import sys, sqlite3, json, collections
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("SELECT images FROM questions WHERE images IS NOT NULL AND images<>'' AND images<>'[]' LIMIT 4000").fetchall()
pref = collections.Counter()
samples = []
for (s,) in rows:
    try: arr = json.loads(s)
    except Exception: continue
    for p in arr if isinstance(arr, list) else []:
        p = str(p)
        key = p.split('/')[0] if '/' in p else p[:8]
        pref[key] += 1
        if len(samples) < 6: samples.append(p)
print("图片路径前缀分布:", pref.most_common(10))
print("样本:", samples)
print("有图题数:", c.execute("SELECT COUNT(*) FROM questions WHERE images IS NOT NULL AND images<>'' AND images<>'[]'").fetchone()[0])
