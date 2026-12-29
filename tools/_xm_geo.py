# -*- coding: utf-8 -*-
import csv, sqlite3, re, collections, pymupdf
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\跨题合并_20261205.csv", encoding="utf-8-sig")))
pdfrows = []
for r in rows:
    e, p = c.execute("select ext, path from resources where id=?", (int(r["卷id"]),)).fetchone()
    if e == ".pdf": pdfrows.append((r, p))
print("PDF 对", len(pdfrows))
NUM = re.compile(r"^\s*(\d{1,3})\s*[．.、]")
def lines_with_y(doc):
    out = []
    for pno in range(doc.page_count):
        ws = doc[pno].get_text("words")
        bykey = collections.defaultdict(list)
        for w in ws: bykey[(w[5], w[6])].append(w)
        for k, arr in bykey.items():
            arr.sort(key=lambda x: x[0])
            txt = "".join(a[4] for a in arr)
            out.append((pno, min(a[1] for a in arr), max(a[3] for a in arr), txt))
    out.sort(key=lambda x: (x[0], x[1]))
    return out
cache = {}
confirm = 0; deny = 0; cannot = 0; detail = []
for r, path in pdfrows:
    if path not in cache:
        d = pymupdf.open(path)
        cache[path] = lines_with_y(d)
    lines = cache[path]
    # 题号位置
    seqpos = {}
    for pno, y0, y1, t in lines:
        m = NUM.match(t)
        if m:
            s = int(m.group(1))
            if s not in seqpos: seqpos[s] = (pno, y0)
    a_stem = c.execute("select stem from questions where id=?", (int(r["前题id"]),)).fetchone()[0] or ""
    b_seq = int(r["后seq"]) if r["后seq"].isdigit() else -1
    tail = re.sub(r"\s+", "", a_stem)[-16:]
    bp = seqpos.get(b_seq)
    ap = None
    for pno, y0, y1, t in lines:
        if tail and tail in re.sub(r"\s+", "", t):
            ap = (pno, y0); break
    if not bp or not ap:
        cannot += 1; detail.append((r["卷id"], r["前seq"], "无法定位", bool(bp), bool(ap))); continue
    if ap > bp:
        confirm += 1; detail.append((r["卷id"], r["前seq"], "确认吞并", ap, bp))
    else:
        deny += 1; detail.append((r["卷id"], r["前seq"], "误报", ap, bp))
print("确认吞并", confirm, "| 误报", deny, "| 无法定位", cannot)
for d in detail[:14]: print("  ", d)
