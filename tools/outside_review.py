# -*- coding: utf-8 -*-
"""池外 418,762 专项复判（只读，16 进程），分可删除/可修复/保留三档。

分档口径（沿用前序）：
  DEL  结构坏不可救：可彻底删除
  FIX  规则可修：opt_resid 截尾 / sci_sup 上标 / missing_script 缺脚本
  IMG  题干引图却无 IMG 引用（缺图档，上一轮已清，复判复核）
  WARN 长材料 stem_long，保留观察
  KEEP 复判无命中：题干结构干净，再细分有答案/无答案、带图/无图

用法：python tools/outside_review.py [--workers 16]
"""
import sqlite3, os, re, sys, csv, time, datetime
import multiprocessing as mp
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qa

DB = r"E:\jin\netclass\data\app.db"
WORKERS = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 16

DEL = {"relic_stem", "opt_stack", "opt_bad", "stem_garbled", "stem_ans_block",
       "mix_opt", "ans_is_stem", "img_missing", "sqrt_hole", "footer", "stem_next_q", "fffd",
       "ans_leak", "stem_has_ans", "stem_tail_title", "empty_stem",
       "bare_stem", "stem_tail_open", "ans_empty_bracket"}
# img_head：断头标记但图文件全部落地（多在解析区），补闭合即可修；
# analysis_mixed / anl_swallow：题干+答案完整，仅解析串题，清解析尾即可修。
FIX = {"opt_resid", "sci_sup", "missing_script", "img_head", "analysis_mixed", "anl_swallow"}
IMG = {"img_ref_absent"}
WARN = {"stem_long"}

IMG_REF = re.compile(r"如图|下图|上图|右图|左图|图中|见图|图①|图②|图③|图所示|图\s*[1-9]")
IMG_TAG = "【IMG:"
SQRT_HOLE = re.compile(r"√\s*[，,。、；;：:）)\n]|√\s*$")
SQRT_TICK = re.compile(r"[（(][^）)]*√|√[^√\n]*[一-鿿]|[一-鿿、]√|√\s*[一-鿿]")


def extra_check(q):
    out = []
    s = q["stem"] or ""
    if IMG_REF.search(s) and IMG_TAG not in s:
        if IMG_TAG not in (q.get("options") or "") and IMG_TAG not in (q.get("analysis") or ""):
            out.append(("img_ref_absent", 2, "题干提及图但全文无 IMG 引用"))
    if SQRT_HOLE.search(s) and not SQRT_TICK.search(s):
        out.append(("sqrt_hole", 2, "根号后被开方内容缺失"))
    return out


def norm_detail(d):
    """check_q 个别判据返回 dict（含 detail/patch），统一规范成字符串。"""
    if isinstance(d, dict):
        d = d.get("detail", "")
    return "" if d is None else str(d)


def bucket_of(flag):
    if flag in DEL: return "DEL"
    if flag in FIX: return "FIX"
    if flag in IMG: return "IMG"
    if flag in WARN: return "WARN"
    return "DEL"


def worker(seg):
    lo, hi = seg
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True, timeout=120)
    con.execute("PRAGMA busy_timeout=300000")
    smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
    rows = con.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,
        coalesce(has_answer,0),coalesce(pickable,0) FROM questions
        WHERE pickable=0 AND id BETWEEN ? AND ?""", (lo, hi))
    hits = []
    for d in rows:
        qid, rid, seq, qtype, stem, options, answer, analysis, images, ha, pk = d
        def _s(x): return x if isinstance(x, str) else ("" if x is None else str(x))
        q = {"id": qid, "resource_id": rid, "seq": seq, "qtype": qtype, "stem": _s(stem),
             "options": _s(options), "answer": _s(answer), "analysis": _s(analysis),
             "images": _s(images), "has_answer": ha, "pickable": pk, "_subject": smap.get(rid, "")}
        try:
            flags = [(f, s, norm_detail(dtl)) for f, s, dtl in qa.check_q(q)] + extra_check(q)
        except Exception as e:
            flags = [("scan_error", 1, str(e)[:60])]
        if not flags:
            hits.append((qid, rid, qtype, ha, "KEEP", "-", "", (stem or "")[:80].replace("\n", " ")))
            continue
        # 取最严重一档归类（DEL 优先于 FIX/WARN）
        order = ["DEL", "FIX", "IMG", "WARN"]
        best = None
        for f, s, dtl in flags:
            b = bucket_of(f)
            if best is None or order.index(b) < order.index(best[0]):
                best = (b, f, s, dtl)
        b, f, s, dtl = best
        hits.append((qid, rid, qtype, ha, b, f, s, (dtl or "")[:60],
                     (stem or "")[:80].replace("\n", " ")))
    con.close()
    return hits


def main():
    t0 = time.time()
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    mn, mx = con.execute("SELECT min(id),max(id) FROM questions").fetchone()
    total = con.execute("SELECT count(*) FROM questions WHERE pickable=0").fetchone()[0]
    con.close()
    print("池外题", total, "id", mn, mx, "workers", WORKERS)

    step = (mx - mn) // WORKERS + 1
    segs = [(mn + i*step, min(mx, mn + (i+1)*step - 1)) for i in range(WORKERS)]
    allhits = []
    with mp.Pool(WORKERS) as pool:
        for res in pool.map(worker, segs):
            allhits += res
    print("复判完成", len(allhits), "耗时 %.1fs" % (time.time() - t0))

    by = Counter(h[4] for h in allhits)
    print("\n=== 分档 ===")
    for b in ("DEL", "FIX", "IMG", "WARN", "KEEP"):
        print("  %-5s %8d" % (b, by[b]))

    by_flag = Counter((h[4], h[5]) for h in allhits)
    print("\n=== DEL/FIX/IMG/WARN 明细 ===")
    for (b, f), n in sorted(by_flag.items()):
        if b != "KEEP":
            print("  %-5s %-20s %8d" % (b, f, n))

    # KEEP 再细分：有答案/无答案 × 带图/无图
    keep = [h for h in allhits if h[4] == "KEEP"]
    kp = Counter(("有答案" if h[3] == 1 else "无答案") for h in keep)
    print("\n=== KEEP 答案分布 ===", dict(kp))

    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    out = r"E:\jin\netclass\data\export\outside_review_%s.csv" % stamp
    with open(out, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp)
        w.writerow(["qid", "rid", "qtype", "has_answer", "bucket", "flag", "sev", "detail", "stem"])
        for h in sorted(allhits, key=lambda x: (x[4], x[5], int(x[0]))):
            w.writerow(h)
    print("\n清单", out, len(allhits))


if __name__ == "__main__":
    main()
