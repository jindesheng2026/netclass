# -*- coding: utf-8 -*-
"""把单进程复判清单 outside_count_*.csv 归成最终分层，导出分层清单 + 汇总。
DEL 低误伤 / DEL 待收紧 / FIX 可修 / IMG 缺图 / WARN 长材料 / KEEP 干净。
另核 img_ref_absent 图文件落地情况。只读。
"""
import sqlite3, os, csv, json, collections, datetime, glob

ROOT = r"E:\jin\netclass"
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect("file:%s?mode=ro" % os.path.join(ROOT, "data", "app.db"), uri=True)

src = sorted(glob.glob(os.path.join(ROOT, "data", "export", "outside_count_*.csv")))[-1]
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))

DEL_SAFE = {"fffd", "bare_stem", "empty_stem", "ans_leak", "ans_empty_bracket", "stem_tail_title"}
DEL_TIGHT = {"stem_next_q", "stem_has_ans", "stem_tail_open"}
FIX = {"opt_resid", "sci_sup", "missing_script", "img_head", "analysis_mixed", "anl_swallow"}
IMG = {"img_ref_absent"}
WARN = {"stem_long"}


def bucket(flag):
    if flag in DEL_SAFE: return "DEL_SAFE"
    if flag in DEL_TIGHT: return "DEL_TIGHT"
    if flag in FIX: return "FIX"
    if flag in IMG: return "IMG"
    if flag in WARN: return "WARN"
    return "KEEP"


# 一题多 flag：取最严重档
order = ["DEL_SAFE", "DEL_TIGHT", "FIX", "IMG", "WARN", "KEEP"]
best = {}
for r in rows:
    b = bucket(r["flag"])
    qid = r["qid"]
    if qid not in best or order.index(b) < order.index(best[qid][0]):
        best[qid] = (b, r)

final = [v[1] for v in best.values()]
for r in final:
    r["bucket"] = bucket(r["flag"])

pool_total = con.execute("SELECT count(*) FROM questions WHERE pickable=0").fetchone()[0]
cnt = collections.Counter(r["bucket"] for r in final)
cnt["KEEP"] = pool_total - len(final)
by_flag = collections.Counter((r["bucket"], r["flag"]) for r in final)

print("池外题", pool_total, "复判命中去重", len(final))
for b in order:
    print("  %-10s %8d" % (b, cnt[b]))
print("\n明细:")
for (b, f), n in sorted(by_flag.items()):
    print("  %-10s %-20s %8d" % (b, f, n))

# img_ref_absent 图落地核验（全部命中，不限被顶档的）
img_ids = [r["qid"] for r in final if r["flag"] == "img_ref_absent"]
tot_img = miss_img = 0
for qid in img_ids:
    d = con.execute("select resource_id,images from questions where id=?", (qid,)).fetchone()
    if not d: continue
    rid, images = d
    try: imgs = json.loads(images or "[]")
    except: imgs = []
    for x in imgs:
        tot_img += 1
        if not os.path.exists(os.path.join(MEDIA, str(rid), x)):
            miss_img += 1
print("\nIMG 缺图题", len(img_ids), "images内图", tot_img, "文件缺失", miss_img)

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
out = os.path.join(ROOT, "data", "export", f"outside_bucket_{stamp}.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "qtype", "has_answer", "bucket", "flag", "sev", "detail", "stem"])
    for r in sorted(final, key=lambda x: (x["bucket"], x["flag"], int(x["qid"]))):
        w.writerow([r["qid"], r["rid"], r["qtype"], r["has_answer"], r["bucket"], r["flag"],
                    r["sev"], r["detail"], r.get("stem", "")])
print("清单", out, len(final))
con.close()
