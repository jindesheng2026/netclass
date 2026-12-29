# -*- coding: utf-8 -*-
"""#9 池外可彻底删除候选归类（只读）。
读 struct_scan 清单 + 主进程补判 scan_error，按处置分档导出：
  DEL  结构坏不可救：可彻底删除
  FIX  可规则修复（opt_resid 截尾 / sci_sup 上标）：保留待修
  IMG  缺图待回原卷补图：保留挂标
  KEEP 补判无命中的干净题：保留
"""
import sqlite3, csv, sys, os, collections, datetime
ROOT = r"E:\jin\netclass"; sys.path.insert(0, ROOT)
import qa
DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)

SRC = r"E:\jin\netclass\data\export\struct_scan_20261217_1354.csv"
rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))

DEL = {"relic_stem","opt_stack","anl_swallow","opt_bad","stem_garbled","stem_ans_block",
"mix_opt","ans_is_stem","img_missing","sqrt_hole","footer","stem_next_q","fffd","ans_leak",
"stem_has_ans","stem_tail_title","analysis_mixed","img_head","stem_long"}
FIX = {"opt_resid","sci_sup"}
IMG = {"img_ref_absent"}

# 补判 scan_error
err = [r for r in rows if r["flag"] == "scan_error"]
resolved = []
for r in err:
    qid = int(r["qid"])
    d = con.execute("""select id,resource_id,seq,qtype,stem,options,answer,analysis,images
        from questions where id=?""", (qid,)).fetchone()
    if not d: continue
    q = {"id": d[0],"resource_id": d[1],"seq": d[2],"qtype": d[3],"stem": d[4] or "",
         "options": d[5] or "","answer": d[6] or "","analysis": d[7] or "","images": d[8] or ""}
    fs = [f for f, _, _ in qa.check_q(q)]
    if not fs:
        resolved.append({**r, "flag": "KEEP", "bucket": "KEEP"})
    else:
        # 取最严重的一个 flag 归类
        for f in fs:
            bucket = "DEL" if f in DEL else "FIX" if f in FIX else "IMG" if f in IMG else "DEL"
            resolved.append({**r, "flag": f, "bucket": bucket})
            break

# 非 error 行归类
def bucket(flag):
    if flag in DEL: return "DEL"
    if flag in FIX: return "FIX"
    if flag in IMG: return "IMG"
    return "DEL"

final = []
for r in rows:
    if r["flag"] == "scan_error": continue
    final.append({**r, "bucket": bucket(r["flag"])})
final += resolved

# 只统计池外
pool = [r for r in final if r["pickable"] == "0"]
cnt = collections.Counter(r["bucket"] for r in pool)
print("池外候选分档:", dict(cnt))
by_flag = collections.Counter((r["bucket"], r["flag"]) for r in pool)
for (b, f), n in sorted(by_flag.items()):
    print(f"  {b:4s} {f:20s} {n}")

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
out = os.path.join(ROOT, "data", "export", f"purge_candidate_{stamp}.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid","rid","qtype","bucket","flag","sev","detail","stem"])
    for r in sorted(pool, key=lambda x: (x["bucket"], x["flag"], int(x["qid"]))):
        w.writerow([r["qid"], r["rid"], r["qtype"], r["bucket"], r["flag"], r["sev"], r["detail"], r["stem"]])
print("清单", out, len(pool))
con.close()