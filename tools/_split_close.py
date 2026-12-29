# -*- coding: utf-8 -*-
import sqlite3, csv, os, re, json, glob, collections
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
HEAD_OPEN = re.compile(r"【IMG:([A-Za-z0-9_.-]+)(?!】)")
u = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "outside_unsalvage_*.csv")))[-1], encoding="utf-8-sig")))
fc = [r for r in u if r["bucket"] == "F_CLOSE"]

def load(qid):
    d = con.execute("SELECT qtype,stem,options,answer,analysis,images,coalesce(has_answer,0) FROM questions WHERE id=?", (qid,)).fetchone()
    if not d: return None
    return d

def landed(rid, imgs):
    try: arr = json.loads(imgs or "[]")
    except Exception: return 0, 0
    n = sum(1 for x in arr if os.path.exists(os.path.join(MEDIA, str(rid), str(x))))
    return n, len(arr)

grp = collections.Counter()
rows_out = []
for r in fc:
    d = load(r["qid"])
    if not d: continue
    qt, st, op, an, al, im, ha = d
    nland, nreg = landed(r["rid"], im)
    an, al, st, op, im = an or "", al or "", st or "", op or "", im or ""
    no_ans = not an.strip(); no_anl = not al.strip()
    fs = re.sub(r"[\s\u3000]", "", st)
    has_ans = ha == 1 or an.strip()
    # 断头能否前缀补全（同 v2）
    idx = [(x, os.path.exists(os.path.join(MEDIA, str(r["rid"]), str(x)))) for x in (json.loads(im or "[]") if im else [])]
    def match(tok):
        cand = [f for f, ok in idx if ok and (f.startswith(tok) or tok.startswith(f))]
        return len(cand) == 1
    can_fix = all(match(m.group(1)) for f in (st, op, an, al) for m in HEAD_OPEN.finditer(f or "")) if any("【IMG:" in (f or "") for f in (st,op,an,al)) else False
    if can_fix:
        grp["可补全48"] += 1; kind = "C_FIX"
    elif has_ans and len(fs) >= 12:
        grp["有答案题干完整仅图缺"] += 1; kind = "C_IMG_KEEP"
    elif no_ans and no_anl and nland == 0:
        grp["无答无解析图缺残题"] += 1; kind = "C_BARE"
    elif len(fs) < 12:
        grp["题干残缺"] += 1; kind = "C_SHORT"
    else:
        grp["其他(有解析/半残)"] += 1; kind = "C_OTHER"
    rows_out.append((r["qid"], r["rid"], qt, ha, kind, nland, nreg, len(fs), no_ans, no_anl, (st or "")[:70]))

print("F_CLOSE 细分:", dict(grp))
for kind in ["C_BARE", "C_SHORT", "C_OTHER", "C_IMG_KEEP"]:
    ex = [x for x in rows_out if x[4] == kind]
    print("\n==", kind, len(ex))
    for x in ex[:4]: print("  ", x[0], "land", x[5], "/", x[6], "fs", x[7], "noAns", x[8], "noAnl", x[9], repr(x[10]))
con.close()
