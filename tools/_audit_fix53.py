# -*- coding: utf-8 -*-
import sqlite3, csv, os, re, json, glob, random
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
HEAD_OPEN = re.compile(r"【IMG:([A-Za-z0-9_.-]+)(?!】)")
fix = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "outside_fix_*.csv")))[-1], encoding="utf-8-sig")))
print("修复档", len(fix), dict(csv.DictReader and __import__("collections").Counter(r["kind"] for r in fix)))

close = [r for r in fix if r["kind"] == "FIX_CLOSE"]
emb = [r for r in fix if r["kind"] == "FIX_EMBED"]
print("\n== FIX_CLOSE 样本：断头→完整名映射 ==")
for r in random.sample(close, min(6, len(close))):
    d = con.execute("SELECT stem,options,answer,analysis,images FROM questions WHERE id=?", (r["qid"],)).fetchone()
    idx = [(x, os.path.exists(os.path.join(MEDIA, str(r["rid"]), str(x)))) for x in (json.loads(d[4] or "[]") if d[4] else [])]
    print("\nqid", r["qid"], "rid", r["rid"])
    for f, v in zip(["stem","opt","ans","anl"], d[:4]):
        if isinstance(v, str) and "【IMG:" in v:
            for m in HEAD_OPEN.finditer(v):
                tok = m.group(1)
                cand = [x for x, ok in idx if ok and (x.startswith(tok) or tok.startswith(x))]
                print("   ", f, repr(tok), "→", cand)

print("\n== FIX_EMBED 剥回预览 ==")
for r in emb:
    d = con.execute("SELECT stem,answer,analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
    print("  ", r["qid"], "题干:", repr(d[0][:55]), "| 答案:", repr(d[1][:20]))
con.close()
