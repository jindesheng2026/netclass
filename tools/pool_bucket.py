# -*- coding: utf-8 -*-
"""在池复判分档 + TIGHT 二次收紧（只读，dry 清单）。

口径沿用第七/八轮：
  DEL_SAFE 真坏：bare_stem / empty_stem / opt_resid
  DEL_TIGHT：stem_next_q / stem_has_ans / stem_tail_open → 收紧细分
  FIX：analysis_mixed / img_head / missing_script
  IMG：img_ref_absent；WARN：stem_long / stem_tail_title / ans_empty_bracket
"""
import sqlite3, os, csv, sys, collections, datetime, glob, re
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
import qa

DB = os.path.join(ROOT, "data", "app.db"); EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)

src = sorted(glob.glob(os.path.join(EXP, "pool_count_*.csv")))[-1]
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))

def load(qid):
    d = con.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,
        coalesce(has_answer,0) FROM questions WHERE id=?""", (qid,)).fetchone()
    if not d: return None
    return {"id": d[0], "resource_id": d[1], "seq": d[2], "qtype": d[3], "stem": d[4] or "",
            "options": d[5] or "", "answer": d[6] or "", "analysis": d[7] or "",
            "images": d[8] or "", "has_answer": d[9]}

HEAD_PARSE = re.compile(r"^\s*(答案|解析|∵|∴|故选|【答案】|【解析】)")
EMBED_ANS = re.compile(r"[=＝]\s*[-−]?\d|[＝=]\s*[A-D]|是\s*[-−]?\d|为\s*[-−]?\d")

SAFE = {"bare_stem", "empty_stem", "opt_resid"}
TIGHT = {"stem_next_q", "stem_has_ans", "stem_tail_open"}
FIX = {"analysis_mixed", "img_head", "missing_script"}
IMG = {"img_ref_absent"}
WARN = {"stem_long", "stem_tail_title", "ans_empty_bracket", "missing_script"}

bucket, keep = {}, []
stat = collections.Counter(); tight_stat = collections.Counter()
byq = collections.defaultdict(list)
for r in rows: byq[r["qid"]].append(r)

for qid, rs in byq.items():
    flags = {r["flag"]: r for r in rs}
    q = load(qid)
    if q is None: continue
    # 取最严重档
    first = next(iter(rs))
    flag = first["flag"]
    if flag in SAFE:
        bucket[qid] = ("DEL_SAFE", flag); stat["DEL_SAFE"] += 1
    elif flag in TIGHT:
        st = q["stem"]
        if flag == "stem_next_q":
            sev = first["sev"]
            if sev == "1":
                bucket[qid] = ("DEL_TIGHT", flag); tight_stat["next_q_sev1待核"] += 1
            else:
                keep.append({**first, "tight": "next_q材料合并warn留"}); tight_stat["next_q_sev2剔"] += 1
        elif flag == "stem_has_ans":
            if HEAD_PARSE.search(st):
                bucket[qid] = ("DEL_TIGHT", flag); tight_stat["has_ans整段解析删"] += 1
            elif EMBED_ANS.search(st):
                keep.append({**first, "tight": "has_ans嵌答案→剥回修"}); tight_stat["has_ans嵌答案剔"] += 1
            else:
                keep.append({**first, "tight": "has_ans误报留"}); tight_stat["has_ans误报剔"] += 1
        elif flag == "stem_tail_open":
            no_img = q["images"] in ("", "[]"); no_ans = not q["answer"].strip()
            if no_img and no_ans:
                bucket[qid] = ("DEL_TIGHT", flag); tight_stat["tail_open悬空删"] += 1
            else:
                keep.append({**first, "tight": "tail_open有图/有答剔"}); tight_stat["tail_open剔"] += 1
    elif flag in FIX:
        bucket[qid] = ("FIX", flag); stat["FIX"] += 1
    elif flag in IMG:
        bucket[qid] = ("IMG", flag); stat["IMG"] += 1
    elif flag in WARN:
        bucket[qid] = ("WARN", flag); stat["WARN"] += 1
    else:
        bucket[qid] = ("KEEP", flag); stat["KEEP"] += 1

print("分档:", dict(stat))
print("TIGHT 收紧:", dict(tight_stat))
bf = collections.Counter((b, f) for b, f in bucket.values())
for k, n in bf.most_common(): print("  ", k, n)

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
out_b = os.path.join(EXP, f"pool_bucket_{stamp}.csv")
with open(out_b, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "qtype", "has_answer", "bucket", "flag", "sev", "detail"])
    for qid, (b, f) in bucket.items():
        r = next(x for x in rows if x["qid"] == qid)
        w.writerow([qid, r["rid"], r["qtype"], r["has_answer"], b, f, r["sev"], r["detail"]])
out_k = os.path.join(EXP, f"pool_tightkeep_{stamp}.csv")
with open(out_k, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "qtype", "has_answer", "flag", "sev", "tight", "detail"])
    for r in keep: w.writerow([r["qid"], r["rid"], r["qtype"], r["has_answer"], r["flag"], r["sev"], r["tight"], r["detail"]])
print("清单", out_b, len(bucket), " 剔出", out_k, len(keep))
con.close()
