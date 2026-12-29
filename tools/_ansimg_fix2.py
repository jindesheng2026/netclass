# -*- coding: utf-8 -*-
"""按「段」重做答案图修复：只处理真正没有 】 的那一段，污染标记（【IMG₆:）只归一化不动内容
先把上一版改坏的 119 条恢复成原文，再按段修一遍。
用法：python tools\_ansimg_fix2.py [--write]
"""
import os, sys, re, json, glob, sqlite3, shutil, collections
os.chdir(r"E:\jin\netclass")
SOLID = re.compile(r"【IMG:([^】]+)】")
BAD = re.compile(r"【IMG[^:：】]{1,8}[:：]")
PUNCT = set("，。、；：？！“”‘’（）()《》[]…—·,.;:?\"'" + " -=*_/\\|<>")
ALT = (".png", ".jpg", ".jpeg", ".wmf", ".emf")
WRITE = "--write" in sys.argv

bp = sorted(glob.glob(r"data\backup\答案图修复_*.json"))[-1]
data = json.load(open(bp, encoding="utf-8"))
conn = sqlite3.connect(r"data/app.db", timeout=60)

st = collections.Counter()
rows = []
for x in data:
    qid, rid, old = x["qid"], x["rid"], x["old"]
    pos = [m.start() for m in re.finditer("【IMG", old)]
    out, last = [], 0
    for i, s in enumerate(pos):
        e = pos[i + 1] if i + 1 < len(pos) else len(old)
        seg = old[s:e]
        out.append(old[last:s])
        last = e
        if "】" in seg:
            m = BAD.match(seg)
            if m:                       # 污染标记：只把「【IMG₆:」改成「【IMG:」
                seg = "【IMG:" + seg[len(m.group(0)):]
                st["归一化污染标记"] += 1
            out.append(seg)
            continue
        # 真正没有闭合的一段：找唯一同名文件补全，找不到就整段删
        core = seg[5:].strip()
        core = re.sub(r"^\s*", "", core)
        cand = []
        for d in (os.path.join("data/media", str(rid)),):
            if os.path.isdir(d):
                for f in os.listdir(d):
                    if core and f.startswith(core) and os.path.splitext(f)[1].lower() in ALT:
                        cand.append(f)
        if len(cand) == 1:
            out.append("【IMG:%s】" % cand[0])
            st["补全"] += 1
        else:
            st["删断段"] += 1
        last = e
    out.append(old[last:])
    new = "".join(out).strip(" ；，\n")
    # 没有闭合的那一段处理完了；剩下的完整标记若在自己卷目录找不到图，先尝试从「文件名卷号」目录搬，搬不到再删标记
    for fn in SOLID.findall(new):
        root = os.path.splitext(fn)[0]
        dstd = os.path.join("data/media", str(rid))
        if any(os.path.exists(os.path.join(dstd, root + e)) for e in ALT):
            continue
        m = re.match(r"p(\d+)_", fn)
        dans = os.path.join("data/media", m.group(1)) if m else None
        got = False
        if dans and os.path.isdir(dans):
            for e in ALT:
                p = os.path.join(dans, root + e)
                if os.path.exists(p):
                    got = True
                    if WRITE:
                        os.makedirs(dstd, exist_ok=True)
                        q = os.path.join(dstd, root + e)
                        if not os.path.exists(q):
                            shutil.copy2(p, q)
                    st["搬图"] += 1
                    break
        if not got:
            new = re.sub(r"【IMG:%s】[ \t]*" % re.escape(fn), "", new)
            st["删无源标记"] += 1
    body = new.replace("【IMG:", "").replace("】", "")
    if not body.strip() or all(ch in PUNCT or ch.isspace() for ch in body):
        new = ""
        st["答案清空→待补"] += 1
    rows.append([qid, rid, old, new, x["type"]])

print(dict(st), "| 涉及", len(rows))
if WRITE:
    conn.execute("BEGIN")
    for qid, rid, old, new, typ in rows:
        conn.execute("UPDATE questions SET answer=?, has_answer=? WHERE id=?",
                     (new, 1 if new else 0, qid))
    conn.commit()
    for rid in sorted({r[1] for r in rows}):
        n = conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1",
                         (rid,)).fetchone()[0]
        conn.execute("UPDATE resources SET answer_count=? WHERE id=?", (n, rid))
    conn.commit()

ok = sum(1 for qid, rid, old, new, typ in rows
         if (conn.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0] or "") == new)
print("落库复核 %d / %d" % (ok, len(rows)))
with open(r"data\export\答案图修复_明细.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f) if False else __import__("csv").writer(f)
    w.writerow(["题目id", "试卷rid", "类型", "原答案", "修后答案"])
    w.writerows([[q, r, t, o.replace("\n", " "), n.replace("\n", " ")] for q, r, o, n, t in rows])
