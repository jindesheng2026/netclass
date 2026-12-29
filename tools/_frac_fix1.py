# -*- coding: utf-8 -*-
"""单卷分式重建：把 PDF 上下拆行的分子/分母合回 a/b，按题号区间切题
用法：python _frac_fix1.py <rid> [--write] [--all]
"""
import os, re, sys, json, datetime, sqlite3
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz

SMALL = 9.6
DY_MIN, DY_MAX = 9.0, 13.5
WRITE = "--write" in sys.argv
ALLQ = "--all" in sys.argv
rid = int([a for a in sys.argv[1:] if a.isdigit()][0])

CJK = re.compile(r"[\u4e00-\u9fff]")

def page_spans(page):
    d = page.get_text("dict")
    out = []
    for b in d["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            for s in l["spans"]:
                t = s["text"]
                if not t.strip():
                    continue
                out.append({"x0": s["bbox"][0], "y0": s["bbox"][1], "x1": s["bbox"][2], "y1": s["bbox"][3],
                            "sz": round(s["size"], 2), "t": t})
    return out

def cx(s):
    return (s["x0"] + s["x1"]) / 2.0

def build(spans, y_lo, y_hi):
    sub = [s for s in spans if y_lo <= s["y0"] < y_hi]
    used = set()
    fracs = []
    for i, s in enumerate(sub):
        if s["sz"] > SMALL or i in used:
            continue
        best = None; bj = -1
        for j, t in enumerate(sub):
            if j == i or j in used or t["sz"] > SMALL:
                continue
            dy = t["y0"] - s["y0"]
            if not (DY_MIN <= dy <= DY_MAX):
                continue
            if abs(cx(t) - cx(s)) <= max(6.0, min(s["x1"] - s["x0"], t["x1"] - t["x0"]) * 0.6):
                best = t; bj = j; break
        if best is None:
            continue
        # 分母右侧紧邻的短 token（无中文）并进分母：1/4m 这类
        den = best["t"].strip()
        for k, t2 in enumerate(sub):
            if k in used or k in (i, bj) or t2 is s:
                continue
            if t2["x0"] - best["x1"] > 3 or t2["x0"] < best["x1"] - 1:
                continue
            if abs(t2["y0"] - best["y0"]) > 8.5:
                continue
            tt = t2["t"].strip()
            if not re.fullmatch(r"[A-Za-z0-9\u0370-\u03FF]{1,3}", tt):
                continue
            den += tt
            used.add(k)
            best = dict(best); best["x1"] = t2["x1"]
        num = s["t"].strip()
        used.add(i); used.add(bj)
        need = len(re.sub(r"[\s]", "", den)) > 1
        txt = "%s/%s%s" % (num, "(" if need else "", den)
        if need:
            txt += ")"
        fracs.append({"y": s["y0"], "x": s["x0"], "t": txt})

    rows, cur, cy = [], None, None
    for k, s in enumerate(sub):
        if k in used:
            continue
        if cur is None or abs(s["y0"] - cy) > 6.5:
            if cur:
                rows.append(cur)
            cur = {"y": s["y0"], "items": []}
            cy = s["y0"]
        cur["items"].append((s["x0"], s["t"]))
    if cur:
        rows.append(cur)
    for f in fracs:
        for r in rows:
            if abs(f["y"] - r["y"]) <= 6.5:
                r["items"].append((f["x"], f["t"]))
                break
        else:
            rows.append({"y": f["y"], "items": [(f["x"], f["t"])]})
    rows.sort(key=lambda r: r["y"])
    return ["".join(t for _, t in sorted(r["items"], key=lambda z: z[0])) for r in rows]

def rebuild_paper(pdf, seqs):
    """整页重建后用行首题号切题，返回 {seq: {'page':..,'text':..}}"""
    doc = fitz.open(pdf)
    pages = {}
    heads = []   # (page, line_idx, seq)
    for i, page in enumerate(doc):
        lines = build(page_spans(page), 0, 99999)
        pages[i] = lines
        for k, ln in enumerate(lines):
            m = re.match(r"^(\d{1,3})\s*[．.]", ln.strip())
            if m:
                heads.append((i, k, int(m.group(1))))
    out = {}
    for idx, (pi, li, seq) in enumerate(heads):
        if seq not in seqs:
            continue
        nxt = heads[idx + 1] if idx + 1 < len(heads) else None
        lines = pages[pi]
        if nxt and nxt[0] == pi:
            body = lines[li:nxt[1]]
        else:
            body = lines[li:]
        # 切到解析开始前（题面只到【答案】/【分析】/【详解】）
        cut = len(body)
        for k, ln in enumerate(body):
            if k == 0:
                continue
            if re.search(r"【(答案|分析|详解|点睛|解答|解析)】", ln) or re.match(r"^第\s*\d+\s*页", ln.strip()) \
               or ln.strip() == "页" or "芒果老师资料库" in ln:
                cut = k
                break
        body = body[:cut]
        if body:
            body[0] = re.sub(r"^\d{1,3}\s*[．.]\s*", "", body[0])
        out[seq] = {"page": pi, "text": "\n".join([b for b in body if b.strip()])}
    return out

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
res = c.execute("SELECT path, name FROM resources WHERE id=?", (rid,)).fetchone()
pdf = res["path"]
qs = c.execute("SELECT id, seq, stem, answer FROM questions WHERE resource_id=? ORDER BY seq", (rid,)).fetchall()
print("卷", rid, os.path.basename(pdf), "题", len(qs))
seqs = [q["seq"] for q in qs] if ALLQ else [22]
try:
    got = rebuild_paper(pdf, seqs)
except Exception as e:
    print("重建失败:", e); sys.exit()
print("重建得到", len(got), "题")

changes = []
for q in qs:
    if q["seq"] not in got:
        continue
    new = got[q["seq"]]["text"]
    old = q["stem"] or ""
    imgs = re.findall(r"【IMG:[^】]+】", old)
    if imgs and "【IMG:" not in new:
        new = new + " " + " ".join(dict.fromkeys(imgs))
    if len(new) < 0.85 * len(old):
        print("题%s 跳过：重建更短 %d < %d" % (q["id"], len(new), len(old)))
        continue
    changes.append({"qid": q["id"], "seq": q["seq"], "old": old, "new": new})
    print("\n===== 题%s #%s 页%s =====" % (q["id"], q["seq"], got[q["seq"]]["page"]))
    print("旧: %s" % old[:400].replace("\n", "⏎"))
    print("新: %s" % new[:400].replace("\n", "⏎"))

print("\n拟改 %d 题" % len(changes))
if WRITE and changes:
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    json.dump(changes, open(r"data\backup\分式重建_%s.json" % ts, "w", encoding="utf-8"), ensure_ascii=False)
    with c:
        for ch in changes:
            c.execute("UPDATE questions SET stem=? WHERE id=?", (ch["new"], ch["qid"]))
    print("写库 %d 题，备份 分式重建_%s.json" % (len(changes), ts))
