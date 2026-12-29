# -*- coding: utf-8 -*-
"""RESCUE 2,465 规则修复 dry：img_head 补闭合 / stem_has_ans 剥嵌答案 / analysis_mixed 清尾。
不写库。导出修复计划 CSV + 命中统计 + 预览。"""
import sqlite3, csv, os, re, sys, glob, json, collections, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qa

DB = os.path.join(ROOT, "data", "app.db"); EXP = os.path.join(ROOT, "data", "export")
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

HEAD_OPEN = re.compile(r"【IMG:([A-Za-z0-9_.-]+)(?!】)")
EXT = re.compile(r"\.(png|wmf|emf|jpg|jpeg|gif|bmp)$", re.I)
TM = re.compile(r"题型\s*[一二三四五六七八九十]+")

def base(s): return re.sub(r"\.(png|wmf|emf|jpg|jpeg|gif|bmp).*$", "", s, flags=re.I)
def match_full(tok, idx):
    bt = base(tok)
    if len(bt) < 8: return None
    cand = [f for f, ok in idx if ok and f.startswith(tok) and len(base(f)) - len(bt) <= 1]
    return cand[0] if len(cand) == 1 else None

cs = [x for x in glob.glob(os.path.join(EXP, "outside_keep_keep_20*.csv")) if "bak" not in x]
rows = [r for r in csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")) if r["reason"] == "RESCUE完整"]
print("RESCUE", len(rows))

def load(qid, rid):
    d = con.execute("""SELECT seq,qtype,stem,options,answer,analysis,images,coalesce(has_answer,0)
        FROM questions WHERE id=?""", (qid,)).fetchone()
    if not d: return None
    return {"seq": d[0], "qtype": d[1], "stem": d[2] or "", "options": d[3] or "", "answer": d[4] or "",
            "analysis": d[5] or "", "images": d[6] or "", "ha": d[7], "_subject": smap.get(rid, "")}

plan = []; stat = collections.Counter()
for r in rows:
    q = load(r["qid"], r["rid"])
    if not q: continue
    qd = {"id": int(r["qid"]), "resource_id": int(r["rid"]), "seq": q["seq"], "qtype": q["qtype"],
          "stem": q["stem"], "options": q["options"], "answer": q["answer"], "analysis": q["analysis"],
          "images": q["images"], "has_answer": q["ha"], "pickable": 0, "_subject": q["_subject"]}
    # 1) img_head 补闭合
    idx = []
    try:
        for x in json.loads(q["images"] or "[]"):
            idx.append((str(x), os.path.exists(os.path.join(MEDIA, str(r["rid"]), str(x)))))
    except Exception: pass
    for f in ("stem", "options", "answer", "analysis"):
        v = q[f]
        if not isinstance(v, str) or "【IMG:" not in v: continue
        def sub(mo):
            tok = mo.group(1)
            if not EXT.search(tok): return mo.group(0)
            full = match_full(tok, idx)
            return "【IMG:%s】" % full if full else mo.group(0)
        nv = HEAD_OPEN.sub(sub, v)
        if nv != v:
            plan.append((r, "img_close", f, v, nv)); stat["img_close"] += 1
    # 2) stem_has_ans 剥嵌答案
    try:
        d = qa.c_stem_has_ans(qd, {})
    except Exception:
        d = None
    if isinstance(d, dict) and d.get("sev") == 0 and d.get("patch"):
        patch = d["patch"]
        plan.append((r, "strip_ans", "stem", q["stem"], patch.get("stem", q["stem"])))
        if "answer" in patch: plan.append((r, "strip_ans", "answer", q["answer"], patch["answer"]))
        stat["strip_ans"] += 1
    # 3) analysis_mixed 清尾（复用 qa 判据：TM 后尾部出现异号题号）
    try:
        mixed = qa.c_analysis_mixed(qd, {})
    except Exception:
        mixed = None
    a = q["analysis"] or ""
    if mixed:
        m = TM.search(a)
        if m:
            head = a[:m.start()].strip()
            if len(head) >= 15 and not TM.search(head):
                plan.append((r, "mixed_tail", "analysis", a, head)); stat["mixed_tail"] += 1

print("修复动作统计", dict(stat))
# 无动作题
acted = {p[0]["qid"] for p in plan}
print("有修复动作", len(acted), " 无需动作", len(rows) - len(acted))

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
out = os.path.join(EXP, f"outside_rescue_plan_{stamp}.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "act", "field", "old", "new"])
    for r, act, f, old, new in plan:
        w.writerow([r["qid"], r["rid"], act, f, old[:200], new[:200]])
print("计划", out, len(plan))

print("\n===== 预览 =====")
for act in ("img_close", "strip_ans", "mixed_tail"):
    ps = [p for p in plan if p[1] == act]
    print(f"\n-- {act} {len(ps)}")
    for r, _, f, old, new in ps[:4]:
        print(f"  {r['qid']} {f}:\n    旧 {old[:60]!r}\n    新 {new[:60]!r}")
con.close()
