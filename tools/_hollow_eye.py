# -*- coding: utf-8 -*-
import os, json, sqlite3, random
os.chdir(r"E:\jin\netclass")
hits = json.load(open(r"data\_txtbad_scan.json", encoding="utf-8"))
t = [h for h in hits if "空心公式" in (h.get("tags") or [])]
c = sqlite3.connect(r"data/app.db")
random.seed(20261208)
pick = random.sample(t, 12)
for h in pick:
    st = c.execute("SELECT stem FROM questions WHERE id=?", (h["id"],)).fetchone()[0] or ""
    print("--- q%d 卷%d %s ---" % (h["id"], h["rid"], h["subj"]))
    print(st[:220].replace("\n", " ⏎ "))
