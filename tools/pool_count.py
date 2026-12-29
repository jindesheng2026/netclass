# -*- coding: utf-8 -*-
"""权威单进程复判：遍历在池全部题，check_q + extra_check，统计各 flag，导出明细 CSV。
只读不写库。用法：python tools/pool_count.py
"""
import sqlite3, os, re, sys, csv, collections, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qa

DB = r"E:\jin\netclass\data\app.db"
IMG_REF = re.compile(r"如图|下图|上图|右图|左图|图中|见图|图①|图②|图③|图所示|图\s*[1-9]")
IMG_TAG = "【IMG:"
SQRT_HOLE = re.compile(r"√\s*[，,。、；;：:）)\n]|√\s*$")
SQRT_TICK = re.compile(r"[（(][^）)]*√|√[^√\n]*[一-鿿]|[一-鿿、]√|√\s*[一-鿿]")

con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows = con.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,
    coalesce(has_answer,0),coalesce(pickable,0) FROM questions WHERE pickable=1""")

cnt = collections.Counter(); err = 0; total = 0
detail_rows = []
for d in rows:
    total += 1
    qid, rid, seq, qtype, stem, options, answer, analysis, images, ha, pk = d
    def _s(x): return x if isinstance(x, str) else ("" if x is None else str(x))
    q = {"id": qid, "resource_id": rid, "seq": seq, "qtype": qtype, "stem": _s(stem),
         "options": _s(options), "answer": _s(answer), "analysis": _s(analysis),
         "images": _s(images), "has_answer": ha, "pickable": pk, "_subject": smap.get(rid, "")}
    try:
        flags = qa.check_q(q)
        s = q["stem"] or ""
        if IMG_REF.search(s) and IMG_TAG not in s and IMG_TAG not in q["options"] and IMG_TAG not in q["analysis"]:
            flags.append(("img_ref_absent", 2, "题干提及图但全文无 IMG 引用"))
        if SQRT_HOLE.search(s) and not SQRT_TICK.search(s):
            flags.append(("sqrt_hole", 2, "根号后被开方内容缺失"))
    except Exception as e:
        err += 1; flags = [("scan_error", 1, str(e)[:60])]
    for f, s, dtl in flags:
        cnt[f] += 1
        detail_rows.append((qid, rid, qtype, ha, f, s,
                            (str(dtl) if not isinstance(dtl, dict) else str(dtl.get("detail", "")))[:60]))

print("在池总数", total, "scan_error", err)
for f, n in cnt.most_common():
    print("  %-20s %8d" % (f, n))

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
out = r"E:\jin\netclass\data\export\pool_count_%s.csv" % stamp
with open(out, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "qtype", "has_answer", "flag", "sev", "detail"])
    [w.writerow(r) for r in detail_rows]
print("清单", out, len(detail_rows))
con.close()
