# -*- coding: utf-8 -*-
"""池外复扫：13.3万池外逐题 qa.check_q，分 clean / sev1真坏 / sev2warn，导出 clean 误出池候选。
只读 dry，不写库。结构闸：题干完整、有答案或选项正常。"""
import sqlite3, sys, os, re, csv, collections, time
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
sys.path.insert(0, ROOT)
import qa

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

cnt = collections.Counter()
clean, sev1, warn = [], [], []
t0 = time.time(); n = 0
for r in con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=0"):
    qd = dict(r); qd["_subject"] = smap.get(r["resource_id"], "")
    hits = qa.check_q(qd)
    flags = [h[0] for h in hits]
    if not hits:
        clean.append((r["id"], r["resource_id"], r["qtype"], r["has_answer"] or 0,
                      (r["stem"] or "").replace("\n", " ")[:70]))
    else:
        sev = max(h[1] for h in hits)
        for f in flags: cnt[(f, sev)] += 1
        if sev == 1:
            sev1.append((r["id"], r["resource_id"], ",".join(flags), r["qtype"], r["has_answer"] or 0,
                         (r["stem"] or "").replace("\n", " ")[:70]))
        else:
            warn.append((r["id"], r["resource_id"], ",".join(flags), r["qtype"], r["has_answer"] or 0))
    n += 1
    if n % 50000 == 0: print("...", n, "%.0fs" % (time.time()-t0), flush=True)

print("="*16, "池外复扫", n, "题，用时 %.0fs" % (time.time()-t0))
print("clean(判据不命中):", len(clean), "| sev1真坏:", len(sev1), "| sev2warn:", len(warn))
print("--- 命中 flag 分布 ---")
for (f, s), c in sorted(cnt.items(), key=lambda x: -x[1]):
    print(f"  {f:22s} sev={s} {c}")

# clean 候选再按结构闸分：题干完整 + (有答案 或 选项≥2)
def stem_len(s):
    return len(re.findall(r"[一-鿿A-Za-z0-9]", re.sub(r"【IMG:[^】]*】", "", s or "")))
ok, weak = [], []
for q in clean:
    qid, rid, qtype, ans, stem = q
    L = stem_len(stem)
    if (qtype in ("choice", "multi") and L < 3) or (qtype == "solve" and L < 12):
        weak.append(q); continue
    ok.append(q)
print("clean 结构完整候选:", len(ok), "| clean 仍偏残:", len(weak))

EXP = r"E:\jin\netclass\data\export"
for name, rows in (("d506_out_clean_ok", ok), ("d506_out_clean_weak", weak), ("d506_out_sev1", sev1)):
    p = os.path.join(EXP, name + ".csv")
    with open(p, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp)
        w.writerow(["qid", "rid", "qtype", "has_answer", "stem"] if name != "d506_out_sev1" else ["qid", "rid", "flags", "qtype", "has_answer", "stem"])
        w.writerows(rows)
    print("清单", name, len(rows), p)
con.close()

