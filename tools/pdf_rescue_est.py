# -*- coding: utf-8 -*-
import sys, csv, os, sqlite3, collections
sys.path.insert(0, r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass\tools")
import pymupdf, parser as P, pdf_rebuild as R

EXP = r"E:\jin\netclass\data\export"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
ids = []
for fn in ("公式摊平_运算符缺操作数_20261205.csv", "花括号塌陷_20261205.csv"):
    p = os.path.join(EXP, fn)
    if not os.path.exists(p): print("缺", fn); continue
    for row in csv.DictReader(open(p, encoding="utf-8-sig")):
        qid = row.get("题id") or row.get("id")
        if qid: ids.append(int(qid))
ids = list(dict.fromkeys(ids))
print(f"待救 {len(ids)} 题")

byvol = collections.defaultdict(list)
for qid in ids:
    r = c.execute("select resource_id,seq from questions where id=?", (qid,)).fetchone()
    if r: byvol[r[0]].append(r[1])

ok = bcls = other = 0; detail = collections.Counter()
for rid, seqs in byvol.items():
    try:
        path = c.execute("select path from resources where id=?", (rid,)).fetchone()[0]
        if not path.lower().endswith(".pdf"): other += len(seqs); detail["非PDF"] += len(seqs); continue
        doc = pymupdf.open(path); blocks = P._pdf_blocks(doc)
    except Exception:
        other += len(seqs); detail["打开失败"] += len(seqs); continue
    for seq in seqs:
        if seq not in blocks: other += 1; detail["无题块"] += 1; continue
        r, why = R.rebuild(doc, blocks, seq)
        if r: ok += 1
        elif why == "B类": bcls += 1
        else: other += 1; detail[why] += 1
tot = ok + bcls + other
print(f"可修 {ok} / {tot} ({ok*100//max(tot,1)}%)，B类 {bcls}，其他 {other}")
print(dict(detail))
