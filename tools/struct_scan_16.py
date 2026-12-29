# -*- coding: utf-8 -*-
"""全库六类结构问题 16 进程并发扫描（只读，不写库）
六类：
 A 说图没图   img_missing / img_ref_absent（补充：提及图却无 IMG 引用）
 B 题干是解析 ans_is_stem / relic_stem / stem_ans_block / anl_swallow / ans_paper
 C 选项残缺   mix_opt / opt_bad / opt_resid / opt_stack
 D 页脚水印   footer
 E 指数错误   missing_script / sci_sup / pow_mixed
 F 根式公式错 stem_garbled / formula_lost / formula_lost_hint / formula_img_pile
用法：python tools/struct_scan_16.py [--workers 16]
"""
import sqlite3, os, re, sys, csv, time, datetime
import multiprocessing as mp
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qa

DB = r"E:\jin\netclass\data\app.db"
MEDIA = qa.MEDIA
WORKERS = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 16

# check_q 能复算的 Q 类
QFLAGS = {
    "img_missing", "ans_is_stem", "relic_stem", "stem_ans_block", "anl_swallow",
    "mix_opt", "opt_bad", "opt_resid", "opt_stack", "footer",
    "missing_script", "sci_sup", "pow_mixed", "stem_garbled",
}
# 历史脚本打的、check_q 不判的（以库内现有挂标为准，主进程另盘）
LEGACY = {"ans_paper", "formula_lost", "formula_lost_hint", "formula_img_pile", "opt_resid"}

IMG_REF = re.compile(r"如图|下图|上图|右图|左图|图中|见图|图①|图②|图③|图所示|图\s*[1-9]")
IMG_TAG = "【IMG:"
# 根号后空洞：√ 后直接跟标点/行尾/纯空格收尾；√( 括号写法合法，不算
SQRT_HOLE = re.compile(r"√\s*[，,。、；;：:）)\n]|√\s*$")
# 对勾 √（打勾）语境：括号内、前后汉字/顿号，不是根号
SQRT_TICK = re.compile(r"[（(][^）)]*√|√[^√\n]*[一-鿿]|[一-鿿、]√|√\s*[一-鿿]")

def extra_check(q):
    """补充判据：返回 [(flag, sev, detail)]"""
    out = []
    s = q["stem"] or ""
    if IMG_REF.search(s) and IMG_TAG not in s:
        # 图可能挂在选项/解析里，任一位置有引用就不算缺
        if IMG_TAG not in (q.get("options") or "") and IMG_TAG not in (q.get("analysis") or ""):
            out.append(("img_ref_absent", 2, "题干提及图但全文无 IMG 引用"))
    if SQRT_HOLE.search(s) and not SQRT_TICK.search(s):
        out.append(("sqrt_hole", 2, "根号后被开方内容缺失"))
    return out

def worker(seg):
    lo, hi = seg
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True, timeout=120)
    con.execute("PRAGMA busy_timeout=300000")
    smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
    rows = con.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,
        images,coalesce(has_answer,0),pickable FROM questions WHERE id BETWEEN ? AND ?""", (lo, hi))
    hits = []
    for d in rows:
        qid, rid, seq, qtype, stem, options, answer, analysis, images, ha, pickable = d
        def _s(x): return x if isinstance(x, str) else ("" if x is None else str(x))
        q = {"id": qid, "resource_id": rid, "seq": seq, "qtype": qtype, "stem": _s(stem),
             "options": _s(options), "answer": _s(answer), "analysis": _s(analysis), "images": _s(images),
             "has_answer": ha, "pickable": pickable, "_subject": smap.get(rid, "")}
        try:
            for flag, sev, detail in qa.check_q(q):
                if flag in QFLAGS:
                    hits.append((qid, rid, qtype, pickable, flag, sev, (detail or "")[:80],
                                 (stem or "")[:80].replace("\n", " ")))
            for flag, sev, detail in extra_check(q):
                hits.append((qid, rid, qtype, pickable, flag, sev, detail,
                             (stem or "")[:80].replace("\n", " ")))
        except Exception as e:
            import traceback
            tb = traceback.format_exc().strip().splitlines()
            hits.append((qid, rid, qtype, pickable, "scan_error", 1, (tb[-1] if tb else str(e))[:60], ""))
    con.close()
    return hits

def main():
    t0 = time.time()
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    mn, mx = con.execute("SELECT min(id),max(id) FROM questions").fetchone()
    total = con.execute("SELECT count(*) FROM questions").fetchone()[0]
    con.close()
    print("全库题", total, "id", mn, mx, "workers", WORKERS)

    step = (mx - mn) // WORKERS + 1
    segs = [(mn + i*step, min(mx, mn + (i+1)*step - 1)) for i in range(WORKERS)]
    allhits = []
    with mp.Pool(WORKERS) as pool:
        for res in pool.map(worker, segs):
            allhits += res
    print("复算命中", len(allhits), "耗时 %.1fs" % (time.time() - t0))

    from collections import Counter, defaultdict
    by = Counter(); pk = defaultdict(Counter)
    for h in allhits:
        flag, pickable = h[4], h[3]
        by[flag] += 1; pk[flag]["在池" if pickable == 1 else "池外"] += 1
    print("\n=== 复算命中分 flag ===")
    for f, n in by.most_common():
        print("  %-20s %6d  在池 %6d  池外 %6d" % (f, n, pk[f]["在池"], pk[f]["池外"]))

    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    out = r"E:\jin\netclass\data\export\struct_scan_%s.csv" % stamp
    with open(out, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp)
        w.writerow(["qid","rid","qtype","pickable","flag","sev","detail","stem"])
        for h in sorted(allhits, key=lambda x: (x[4], x[0])):
            w.writerow(h)
    print("清单", out, len(allhits))

    # 历史挂标盘点（check_q 不判的）
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    print("\n=== 库内现有历史挂标（legacy）===")
    for f in sorted(LEGACY):
        r = con.execute("""select count(*), sum(q.pickable) from quality_flags f
            join questions q on q.id=f.qid where f.active=1 and f.flag=?""", (f,)).fetchone()
        print("  %-20s %6d  在池 %6d" % (f, r[0] or 0, r[1] or 0))
    con.close()

if __name__ == "__main__":
    main()