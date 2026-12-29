# -*- coding: utf-8 -*-
"""只读：复盘第七轮遗留 FIX/IMG/WARN/剔出集，细分可修/不可修。不写库。"""
import sqlite3, csv, os, re, collections, json, random

ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
MEDIA = os.path.join(ROOT, "data", "media")
EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)

HEAD = re.compile(r"【IMG:")
# 未闭合断头：token 后没有 】
HEAD_OPEN = re.compile(r"【IMG:([A-Za-z0-9_.-]+)(?!】)")
EXT = re.compile(r"\.(png|wmf|emf|jpg|jpeg|gif|bmp)$", re.I)

def closeable(rid, tok):
    """token 是完整文件名且 media 落地 → 可只补闭合。"""
    if not tok or not EXT.search(tok):
        return False
    return os.path.exists(os.path.join(MEDIA, str(rid), tok))

def audit_imghead(rows):
    stat = collections.Counter(); per_q = []; tok_stat = collections.Counter()
    for r in rows:
        qid = r["qid"]; rid = r["rid"]
        d = con.execute("SELECT stem,options,answer,analysis,images FROM questions WHERE id=?", (qid,)).fetchone()
        if not d: continue
        stem, opts, ans, anl, imgs = d
        a_ok = a_bad = a_missing = 0
        pile = 0
        for f, v in [("stem", stem), ("opts", opts), ("ans", ans), ("anl", anl)]:
            if not isinstance(v, str) or "【IMG:" not in v: continue
            pile += len(HEAD.findall(v))
            for m in HEAD_OPEN.finditer(v):
                tok = m.group(1)
                if closeable(rid, tok):
                    a_ok += 1; tok_stat["A_落地"] += 1
                else:
                    # 无扩展名/截断/无名 归 B/C
                    if EXT.search(tok): a_bad += 1; tok_stat["B_截断"] += 1
                    else: a_bad += 1; tok_stat["B_截断"] += 1
        all_bad = a_ok == 0
        clean = pile < 5 and a_bad == 0 and a_missing == 0 and a_ok > 0
        stat["A_可闭合"] += a_ok > 0
        stat["B_截断文件名"] += a_bad > 0
        stat["C_无名断头"] += a_missing > 0
        stat["干净可闭合"] += clean
        stat["无任何落地token"] += all_bad
        per_q.append((qid, rid, pile, a_ok, a_bad, a_missing, "clean" if clean else ("none" if all_bad else "mixed")))
    return stat, per_q, tok_stat

bucket = list(csv.DictReader(open(os.path.join(EXP, "outside_bucket_20261217_1439.csv"), encoding="utf-8-sig")))
by = collections.defaultdict(list)
for r in bucket:
    by[(r["bucket"], r["flag"])].append(r)

print("== img_head 细分 ==")
ih = by[("FIX", "img_head")]
stat, per_q, tok_stat = audit_imghead(ih)
print("题数", len(ih), dict(stat))
print("token级", dict(tok_stat))
pile_dist = collections.Counter()
for qid, rid, pile, a, b, c, k in per_q:
    pile_dist["堆图≥20" if pile >= 20 else ("堆图5-19" if pile >= 5 else "堆图1-4")] += 1
print("堆图分布", dict(pile_dist))
with open(os.path.join(EXP, "fix_imghead_audit.csv"), "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp); w.writerow(["qid", "rid", "pile", "A_close", "B_cut", "C_none", "kind"])
    for row in per_q: w.writerow(row)

print("\n== analysis_mixed 样本 ==")
am = by[("FIX", "analysis_mixed")]
for r in random.sample(am, 5):
    d = con.execute("SELECT stem,options,analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
    print("--", r["qid"], "anl:", (d[2] or "")[:100].replace("\n", " "))
