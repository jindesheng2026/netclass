# -*- coding: utf-8 -*-
import os, json, sqlite3
BK = r"E:\jin\netclass\data\export\_glyph_bak"
KEEP = {737896}          # 本题所在卷保留修复结果
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
files = [f for f in os.listdir(BK) if f.endswith(".json")]
print("备份卷数", len(files))
n = 0; skip = 0
for f in files:
    rid = int(f[:-5])
    if rid in KEEP:
        skip += 1; continue
    rows = json.load(open(os.path.join(BK, f), encoding="utf-8"))
    for r in rows:
        c.execute("update questions set stem=?,options=?,answer=?,analysis=?,images=? where id=?",
                  (r["stem"], r["options"], r["answer"], r["analysis"], r["images"], r["id"]))
        n += 1
c.commit()
print("已还原题数", n, "跳过卷", skip)
q = c.execute("select stem from questions where id=1951532").fetchone()[0]
print("保留校验 #1951532:", q[:60].replace(chr(10), " / "))
