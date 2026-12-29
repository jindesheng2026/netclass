# -*- coding: utf-8 -*-
"""汇总在池处置台账：合并 struct_scan 清单 + 主进程补判 sci_sup（worker 假异常）"""
import sqlite3, csv, sys, os, datetime, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qa

DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)

# 读扫描清单
src = r"E:\jin\netclass\data\export\struct_scan_20261217_1333.csv"
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
pool = [r for r in rows if r["pickable"] == "1"]

# scan_error 主进程补判
err_qids = [r["qid"] for r in pool if r["flag"] == "scan_error"]
extra = []
for qid in err_qids:
    r = con.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images
        FROM questions WHERE id=?""", (qid,)).fetchone()
    q = {"id": r[0], "resource_id": r[1], "seq": r[2], "qtype": r[3], "stem": r[4] or "",
         "options": r[5] or "", "answer": r[6] or "", "analysis": r[7] or "", "images": r[8] or "",
         "_subject": ""}
    try:
        for flag, sev, detail in qa.check_q(q):
            extra.append({"qid": str(r[0]), "rid": str(r[1]), "qtype": r[3], "pickable": "1",
                          "flag": flag, "sev": str(sev), "detail": str(detail)[:80], "stem": (r[4] or "")[:80].replace("\n", " ")})
    except Exception:
        pass

ACTION = {
    "opt_resid": "fix_trim",        # 选项尾残文截尾
    "sci_sup": "fix_sup",           # ×10ⁿ 改上标
    "ans_is_stem": "out_nulled",    # 答案=题干，无有效答案，出池
    "opt_stack": "out_bad",         # 选项图堆题干，修不回，出池
    "img_ref_absent": "reparse_img",# 缺题图，回原卷补图
    "stem_ans_block": "review",
    "mix_opt": "review",
    "opt_bad": "review",
    "footer": "review",
    "sqrt_hole": "review",
}
merged = {}
for r in pool:
    if r["flag"] == "scan_error": continue
    merged[r["qid"]] = r
for e in extra:
    merged[e["qid"]] = e

out = r"E:\jin\netclass\data\export\struct_pool_action_%s.csv" % datetime.datetime.now().strftime("%Y%m%d_%H%M")
cnt = collections.Counter()
with open(out, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "qtype", "flag", "action", "sev", "detail", "stem"])
    for r in sorted(merged.values(), key=lambda x: (x["flag"], int(x["qid"]))):
        act = ACTION.get(r["flag"], "review")
        w.writerow([r["qid"], r["rid"], r["qtype"], r["flag"], act, r["sev"], r["detail"], r["stem"]])
        cnt[(r["flag"], act)] += 1
print("在池台账", out, len(merged))
for (f, a), n in sorted(cnt.items(), key=lambda x: -x[1]):
    print(f"  {f:18s} {a:12s} {n}")
con.close()