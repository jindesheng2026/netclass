# -*- coding: utf-8 -*-
"""池外删除候选定稿（dry）：在 outside_unsalvage 基础上二次收紧。
删：整段解析/答案起头且无答案字段、题干残片、选项残缺无图、纯缺图无答无解析、纯占位残片。
剔（待补答案/人工）：有选项或明确设问仅缺答案；有答案字段的解析片段。
"""
import sqlite3, csv, os, re, json, glob, collections, datetime

ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
src = sorted(glob.glob(os.path.join(EXP, "outside_unsalvage_*.csv")))[-1]
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))

ASK = re.compile(r"分解因式|化简|计算|求证|证明|解方程|不等式|求\s*值|比较|判断|选择")

def load(qid):
    d = con.execute("""SELECT qtype,stem,options,answer,analysis,images,coalesce(has_answer,0)
        FROM questions WHERE id=?""", (qid,)).fetchone()
    if not d: return None
    return {"qtype": d[0], "stem": d[1] or "", "options": d[2] or "", "answer": d[3] or "",
            "analysis": d[4] or "", "images": d[5] or "", "ha": d[6]}

def opt_len(op):
    try:
        a = json.loads(op or "[]"); return len(a) if isinstance(a, list) else 0
    except Exception: return 0

def landed(rid, imgs):
    try: arr = json.loads(imgs or "[]")
    except Exception: return 0
    return sum(1 for x in arr if os.path.exists(os.path.join(MEDIA, str(rid), str(x))))

final_del, final_keep = [], []
stat = collections.Counter()
for r in rows:
    b = r["bucket"]
    if not b.startswith("D_"):
        final_keep.append((r, "留档/可修/挂标")); continue
    q = load(r["qid"])
    if q is None: continue
    nopt = opt_len(q["options"]); nland = landed(r["rid"], q["images"])
    has_ans = q["ha"] == 1 or q["answer"].strip()
    ask = bool(ASK.search(q["stem"]))
    why = r["why"]

    # 收紧：整段解析/答案起头，但有答案字段 → 人工
    if b == "D_RELIC" and has_ans:
        final_keep.append((r, "RELIC有答案→人工")); stat["relic_keep_ans"] += 1; continue
    # 收紧：占位残片，但有选项或明确设问（仅缺答案）→ 待补答案
    if b == "D_PLACEHOLDER" and (nopt >= 2 or ask):
        final_keep.append((r, "有选项/设问缺答案→待补")); stat["need_ans_keep"] += 1; continue
    final_del.append((r, b, why)); stat["DEL_" + b] += 1

print("删除候选", len(final_del), " 剔除", len(final_keep))
print("删除分组", {k: v for k, v in stat.items() if k.startswith("DEL_")})
print("剔除分组", {k: v for k, v in stat.items() if not k.startswith("DEL_")})

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
out_del = os.path.join(EXP, f"outside_del_final_{stamp}.csv")
with open(out_del, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "qtype", "has_answer", "bucket", "why", "flag", "stem", "answer", "analysis", "images"])
    for r, b, why in sorted(final_del, key=lambda x: (x[1], int(x[0]["qid"]))):
        q = load(r["qid"])
        w.writerow([r["qid"], r["rid"], r["qtype"], r["has_answer"], b, why, r["flag"],
                    (q["stem"] or "")[:200], (q["answer"] or "")[:80], (q["analysis"] or "")[:120], q["images"]])
out_keep = os.path.join(EXP, f"outside_del_keep_{stamp}.csv")
with open(out_keep, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "qtype", "has_answer", "bucket", "flag", "keep_reason", "stem"])
    for r, why in final_keep:
        w.writerow([r["qid"], r["rid"], r["qtype"], r["has_answer"], r["bucket"], r["flag"], why, r["stem"][:160]])
print("删除清单", out_del, len(final_del))
print("剔除清单", out_keep, len(final_keep))
con.close()
