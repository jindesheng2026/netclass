# -*- coding: utf-8 -*-
"""批量分式重建：按「分数孤行/空心公式」命中的卷逐卷重建
用法：python _frac_batch.py [--limit N] [--write] [--rids 1,2,3]
"""
import os, re, sys, json, time, datetime, sqlite3, collections
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz

args = sys.argv[1:]
WRITE = "--write" in args
LIMIT = 10
if "--limit" in args:
    LIMIT = int(args[args.index("--limit") + 1])
ONLY = None
if "--rids" in args:
    ONLY = [int(x) for x in args[args.index("--rids") + 1].split(",")]

SMALL = 9.6
DY_MIN, DY_MAX = 9.0, 13.5
LAST_PAGE_HEAD = re.compile(r"^第\s*\d+\s*页\s*共\s*\d+\s*页$|^页$")
CUT_WORD = re.compile(r"【(答案|分析|详解|点睛|解答|解析)】")
NUMHEAD = re.compile(r"^(\d{1,3})\s*[．.]")
DEN_OK = re.compile(r"[A-Za-z0-9\u0370-\u03FF]{1,3}")

def page_spans(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            for s in l["spans"]:
                t = s["text"]
                if t.strip():
                    out.append({"x0": s["bbox"][0], "y0": s["bbox"][1], "x1": s["bbox"][2], "y1": s["bbox"][3],
                                "sz": round(s["size"], 2), "t": t})
    return out

def cx(s):
    return (s["x0"] + s["x1"]) / 2.0

def build(spans):
    sub = spans
    used = set(); fracs = []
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
        den = best["t"].strip()
        for k, t2 in enumerate(sub):
            if k in used or k in (i, bj):
                continue
            if t2["x0"] - best["x1"] > 3 or t2["x0"] < best["x1"] - 1:
                continue
            if abs(t2["y0"] - best["y0"]) > 8.5:
                continue
            tt = t2["t"].strip()
            if not DEN_OK.fullmatch(tt):
                continue
            den += tt; used.add(k)
            best = dict(best); best["x1"] = t2["x1"]
        num = s["t"].strip()
        used.add(i); used.add(bj)
        need = len(re.sub(r"\s", "", den)) > 1
        txt = "%s/%s%s%s" % (num, "(" if need else "", den, ")" if need else "")
        fracs.append({"y": s["y0"], "x": s["x0"], "t": txt})
    rows, cur, cy = [], None, None
    for k, s in enumerate(sub):
        if k in used:
            continue
        if cur is None or abs(s["y0"] - cy) > 6.5:
            if cur:
                rows.append(cur)
            cur = {"y": s["y0"], "items": []}; cy = s["y0"]
        cur["items"].append((s["x0"], s["t"]))
    if cur:
        rows.append(cur)
    for f in fracs:
        for r in rows:
            if abs(f["y"] - r["y"]) <= 6.5:
                r["items"].append((f["x"], f["t"])); break
        else:
            rows.append({"y": f["y"], "items": [(f["x"], f["t"])]})
    rows.sort(key=lambda r: r["y"])
    return ["".join(t for _, t in sorted(r["items"], key=lambda z: z[0])) for r in rows]

def rebuild(pdf, seqs):
    doc = fitz.open(pdf)
    pages, heads = {}, []
    for i, page in enumerate(doc):
        lines = build(page_spans(page))
        pages[i] = lines
        for k, ln in enumerate(lines):
            m = NUMHEAD.match(ln.strip())
            if m:
                heads.append((i, k, int(m.group(1))))
    out = {}
    for idx, (pi, li, seq) in enumerate(heads):
        if seq not in seqs:
            continue
        nxt = heads[idx + 1] if idx + 1 < len(heads) else None
        lines = pages[pi]
        body = lines[li:nxt[1]] if (nxt and nxt[0] == pi) else lines[li:]
        cut = len(body)
        for k, ln in enumerate(body):
            if k == 0:
                continue
            s2 = ln.strip()
            if CUT_WORD.search(ln) or LAST_PAGE_HEAD.match(s2) or "芒果老师资料库" in ln:
                cut = k; break
        body = [b for b in body[:cut] if b.strip()]
        if body:
            body[0] = NUMHEAD.sub("", body[0])
        out[seq] = {"page": pi, "text": "\n".join(body)}
    return out

# 候选卷：扫过的坏相题里，分数孤行/空心公式 命中的卷
hits = json.load(open(r"data\_txtbad_scan.json", encoding="utf-8"))
frac_rids = collections.Counter()
for h in hits:
    if "分数孤行" in h["tags"] or "空心公式" in h["tags"]:
        frac_rids[h["rid"]] += 1
print("分式类候选卷", len(frac_rids), "题", sum(frac_rids.values()))
rids = ONLY or [r for r, _ in frac_rids.most_common(LIMIT)]
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
st = collections.Counter()
changes, skipped = [], []
t0 = time.time()
for rid in rids:
    res = c.execute("SELECT path, name FROM resources WHERE id=?", (rid,)).fetchone()
    if not res or not os.path.exists(res["path"]):
        st["卷缺失PDF"] += 1; continue
    qs = [q for q in c.execute("SELECT id, seq, stem FROM questions WHERE resource_id=?", (rid,)) if q["seq"]]
    cseqs = {q["seq"] for q in qs}
    try:
        got = rebuild(res["path"], cseqs)
    except Exception as e:
        st["重建异常"] += 1; continue
    if not got:
        st["无题号锚"] += 1; continue
    for q in qs:
        if q["seq"] not in got:
            st["题未命中"] += 1; continue
        new = got[q["seq"]]["text"]; old = q["stem"] or ""
        imgs = re.findall(r"【IMG:[^】]+】", old)
        if imgs and "【IMG:" not in new:
            new = new + " " + " ".join(dict.fromkeys(imgs))
        if len(new) < 0.85 * len(old) or len(new) < 8:
            skipped.append({"qid": q["id"], "rid": rid, "seq": q["seq"], "why": "变短", "old": old[:80], "new": new[:80]})
            st["跳过:变短"] += 1; continue
        if new.strip() == old.strip():
            st["无变化"] += 1; continue
        changes.append({"qid": q["id"], "rid": rid, "seq": q["seq"], "old": old, "new": new})
        st["可改"] += 1
print("耗时 %.1fs" % (time.time() - t0), "卷", len(rids), dict(st))
if changes:
    print("\n--- 改动样本 6 条 ---")
    for ch in changes[:6]:
        print("\n题%s(%s#%s)" % (ch["qid"], ch["rid"], ch["seq"]))
        print(" 旧: %s" % ch["old"][:150].replace("\n", "⏎"))
        print(" 新: %s" % ch["new"][:150].replace("\n", "⏎"))
json.dump({"changes": changes, "skipped": skipped, "stat": dict(st)},
          open(r"data\_frac_batch.json", "w", encoding="utf-8"), ensure_ascii=False)
print("落盘 data\\_frac_batch.json")
if WRITE and changes:
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    json.dump(changes, open(r"data\backup\分式批量_%s.json" % ts, "w", encoding="utf-8"), ensure_ascii=False)
    with c:
        for ch in changes:
            c.execute("UPDATE questions SET stem=? WHERE id=?", (ch["new"], ch["qid"]))
    print("写库 %d 题，备份 分式批量_%s.json" % (len(changes), ts))
