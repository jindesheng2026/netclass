# -*- coding: utf-8 -*-
import sys, re, sqlite3, random
sys.path.insert(0, r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass\tools")
import pymupdf, parser as P, pdf_rebuild as R

BR = re.compile(r'(?m)^\s*[ìíîï]\s*$'); OP = re.compile(r'[×÷]\s*[-−]\s*(?:[+＋]|[)）]|$)'); SYM = re.compile(r'[£Å´]')
def broken(s):
    s = s or ''; return bool(BR.search(s) or OP.search(s) or SYM.search(s))

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""select q.resource_id, count(*) n from questions q join resources r on r.id=q.resource_id
  where r.ext='.pdf' and q.pickable=0 group by q.resource_id having n>=5 order by n desc limit 400""").fetchall()
random.seed(7); pick = random.sample(rows, 12)
tot = ok = bcls = bad = 0; vol_ok = 0
for rid, n in pick:
    try:
        path = c.execute("select path from resources where id=?", (rid,)).fetchone()[0]
        doc = pymupdf.open(path); blocks = P._pdf_blocks(doc)
    except Exception as e:
        print(f"卷{rid} 打不开 {e}"); continue
    qs = c.execute("select seq,stem from questions where resource_id=?", (rid,)).fetchall()
    o = b = x = 0
    for seq, stem in qs:
        if seq not in blocks or not broken(stem): continue
        r, why = R.rebuild(doc, blocks, seq)
        if r: o += 1
        elif why == 'B类': b += 1
        else: x += 1
    tot += o + b + x; ok += o; bcls += b; bad += x
    if o: vol_ok += 1
    print(f"  卷{rid}: 可修{o} B类{b} 其他{x}")
print(f"\n抽样 12 卷：塌陷题 {tot}，可修 {ok} ({ok*100//max(tot,1)}%)，B类 {bcls}，其他 {bad}；有产出的卷 {vol_ok}/12")
