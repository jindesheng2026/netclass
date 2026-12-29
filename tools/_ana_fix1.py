# -*- coding: utf-8 -*-
"""解析字段（analysis）图标记修复 第 1 步：断头段 + 污染标记归一化
- 断头段：先按「段」判（【IMG 到下一个【IMG 或串尾之间没有 】）
  · 段内有文件名但被截断 → 在自己卷目录找唯一前缀命中就补全，否则只删标记本体、保留后面的文字
- 污染标记（【IMG₆: / 【IMG₂₉: / 【IMG₃:）→ 只归一化成 【IMG:，内容不动
- 不动 has_answer（解析清空不等于答案没了）
用法：python tools\_ana_fix1.py [--write]
"""
import os, re, sys, json, glob, sqlite3, collections
from datetime import datetime

os.chdir(r"E:\jin\netclass")
WRITE = "--write" in sys.argv
ALT = (".png", ".jpg", ".jpeg", ".gif", ".wmf", ".emf")
BAD = re.compile(r"【IMG[^:：】]{1,8}[:：]")
TOKEN = re.compile(r"[A-Za-z0-9_.\-]+")
FNAME = re.compile(r"^p\d+_.+\.[A-Za-z]{2,4}$")

conn = sqlite3.connect(r"data/app.db", timeout=90)
conn.row_factory = sqlite3.Row

# 卷目录文件缓存
dirs = {}
def files_of(rid):
    rid = str(rid)
    if rid not in dirs:
        d = os.path.join("data/media", rid)
        dirs[rid] = os.listdir(d) if os.path.isdir(d) else []
    return dirs[rid]

def complete(token, rid):
    """在卷目录里按前缀找唯一文件，返回文件名或 None"""
    if not token or len(token) < 4:
        return None
    cand = [f for f in files_of(rid)
            if f.startswith(token) and os.path.splitext(f)[1].lower() in ALT]
    return cand[0] if len(cand) == 1 else None

POLL = set("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹ᵃᵇᶜᵈᵉᶠʰʲᵏˡᵐⁿᵒᵖʳˢᵗᵘᵛʷˣʸᶻ")

def fix_seg(seg, rid, st):
    """seg 以 【IMG 开头、内部没有 】。返回替换文本（坏标记只摘标记本体，后面的文字原样保留）"""
    rest = seg[4:]                      # 去掉「【IMG」这 4 个字符
    k = 0
    while k < len(rest) and k < 8 and rest[k] in POLL:   # 污染字符（下标/上标）
        k += 1
    rest = rest[k:]
    if rest[:1] in (":", "："):
        rest = rest[1:]
    m = TOKEN.match(rest)
    token = m.group(0) if m else ""
    tail = rest[len(token):]
    name = complete(token, rid)
    if name:
        st["补全"] += 1
        return "【IMG:%s】" % name + tail
    st["删标记留文字" if tail.strip() else "删空标记"] += 1
    return tail

st = collections.Counter()
rows = []
q = ("SELECT id, resource_id AS rid, analysis FROM questions "
     "WHERE analysis LIKE '%【IMG%'")
for r in conn.execute(q):
    qid, rid, old = r["id"], r["rid"], r["analysis"] or ""
    pos = [m.start() for m in re.finditer("【IMG", old)]
    if not pos:
        continue
    out, last = [], 0
    for k, s in enumerate(pos):
        e = pos[k + 1] if k + 1 < len(pos) else len(old)
        seg = old[s:e]
        out.append(old[last:s])
        last = e
        if "】" in seg:
            m = BAD.match(seg)
            if m:
                out.append("【IMG:" + seg[len(m.group(0)):])
                st["归一化污染标记"] += 1
            else:
                out.append(seg)
        else:
            out.append(fix_seg(seg, rid, st))
    out.append(old[last:])
    new = "".join(out)
    if new == old:
        continue
    rows.append((qid, rid, old, new))

print(dict(st), "| 改动题数", len(rows))

def diff_win(o, n, pad=45):
    i = 0
    while i < min(len(o), len(n)) and o[i] == n[i]:
        i += 1
    a = o[max(0, i - pad):i + pad].replace("\n", "⏎")
    b = n[max(0, i - pad):i + pad].replace("\n", "⏎")
    return "…%s…\n      → …%s…" % (a, b)

for q0, rid, o, n in rows[:10]:
    print("  题 %s 卷 %s" % (q0, rid))
    print("     ", diff_win(o, n))

if WRITE and rows:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    bp = r"data\backup\解析图修复_%s.json" % ts
    os.makedirs("data/backup", exist_ok=True)
    with open(bp, "w", encoding="utf-8") as f:
        json.dump([{"qid": a, "rid": b, "old": c, "new": d} for a, b, c, d in rows],
                  f, ensure_ascii=False)
    conn.execute("BEGIN")
    for qid, rid, old, new in rows:
        conn.execute("UPDATE questions SET analysis=? WHERE id=?", (new, qid))
    conn.commit()
    ok = 0
    for qid, rid, old, new in rows:
        got = conn.execute("SELECT analysis FROM questions WHERE id=?", (qid,)).fetchone()[0]
        ok += 1 if (got or "") == new else 0
    print("落库复核 %d / %d  备份 %s" % (ok, len(rows), bp))
    import csv
    with open(r"data\export\解析图修复_第1步_明细.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["题目id", "试卷rid", "原解析", "修后解析"])
        for qid, rid, old, new in rows:
            w.writerow([qid, rid, old.replace("\n", " "), new.replace("\n", " ")])
