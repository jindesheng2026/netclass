import os, json, random, sqlite3
os.chdir(r"E:\jin\netclass")
d = json.load(open(r"data\_sym_fix.json", encoding="utf-8"))
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
picks = []
for x in d["changes"]:
    r = c.execute("SELECT subject,name FROM resources WHERE id=?", (x["rid"],)).fetchone()
    if r and r["subject"] != "数学":
        picks.append(x)
random.seed(7)
for x in random.sample(picks, 8):
    rid,k,to = x["rid"],x["ch"],x["to"]
    r = c.execute("SELECT name FROM resources WHERE id=?", (rid,)).fetchone()
    print("="*66); print(rid, r["name"][:44], k, "→", to)
    sh=0
    for q in c.execute("SELECT id,stem,answer,analysis FROM questions WHERE resource_id=? ORDER BY id", (rid,)):
        for fld in ("stem","answer","analysis"):
            v = q[fld] or ""
            if k in v and sh<2:
                i = v.index(k)
                print("  q%d %s: …%s…" % (q["id"],fld, v[max(0,i-40):i+40].replace("\n","⏎")))
                print("     → …%s…" % v[max(0,i-40):i+40].replace(k,to).replace("\n","⏎"))
                sh+=1
        if sh>=2: break
