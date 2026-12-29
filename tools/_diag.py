# -*- coding: utf-8 -*-
import sqlite3, csv, os, re, glob, json, random
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
HEAD_OPEN = re.compile(r"【IMG:([A-Za-z0-9_.-]+)(?!】)")
u = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "outside_unsalvage_*.csv")))[-1], encoding="utf-8-sig")))
fc = [r for r in u if r["bucket"] == "F_CLOSE"]
emb = [r for r in u if r["bucket"] == "K_EMBED"]

print("===== F_CLOSE 抽样6：断头token + 落地 =====")
for r in random.sample(fc, 6):
    d = con.execute("SELECT stem,options,answer,analysis,images FROM questions WHERE id=?", (r["qid"],)).fetchone()
    rid = r["rid"]
    print("\nqid", r["qid"], "rid", rid)
    imgs = d[4] or ""
    print("  images:", repr(imgs[:70]))
    for f, v in zip(["stem","opt","ans","anl"], d[:4]):
        if isinstance(v, str) and "【IMG:" in v:
            toks = HEAD_OPEN.findall(v)
            for t in toks[:3]:
                ok = os.path.exists(os.path.join(MEDIA, str(rid), t))
                print("   ", f, "断头token=", repr(t), "落地=", ok)

print("\n===== K_EMBED 抽样6 =====")
for r in random.sample(emb, 6):
    d = con.execute("SELECT stem,answer,analysis,coalesce(has_answer,0) FROM questions WHERE id=?", (r["qid"],)).fetchone()
    print("\nqid", r["qid"], "ha=", d[3])
    print("  题干:", repr(d[0][:80]))
    print("  答案:", repr((d[1] or "")[:40]))
    print("  解析:", repr((d[2] or "")[:50]))
con.close()
