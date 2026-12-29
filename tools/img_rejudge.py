# -*- coding: utf-8 -*-
"""#11 reparse_img 缺图档复判（只读 dry）。

对挂 active reparse_img 的题逐条复算：
  mislabel  题干/选项/解析任一位置已有【IMG:】标记 → 误标，应清 flag
  bad       check_q 命中 DEL/FIX 结构坏判据 → 归入对应坏档（不硬补图）
  pure      无图标记、也未命中结构坏 → 纯缺图，保留 reparse_img

分组口径与 purge_candidate.py 一致。
用法：python img_rejudge.py [--apply]
"""
import sqlite3, csv, os, sys, collections, datetime

ROOT = r"E:\jin\netclass"; sys.path.insert(0, ROOT)
import qa

DB = os.path.join(ROOT, "data", "app.db")
EXPORT = os.path.join(ROOT, "data", "export")

DEL = {"relic_stem", "opt_stack", "anl_swallow", "opt_bad", "stem_garbled", "stem_ans_block",
       "mix_opt", "ans_is_stem", "img_missing", "sqrt_hole", "footer", "stem_next_q", "fffd",
       "ans_leak", "stem_has_ans", "stem_tail_title", "analysis_mixed", "img_head",
       "empty_stem", "bare_stem", "stem_tail_open", "ans_empty_bracket"}
FIX = {"opt_resid", "sci_sup", "missing_script"}
WARN = {"stem_long"}  # 仅 warn：>1200 字阅读材料，不删不补，保留观察

IMG_TAG = "【IMG:"


def classify(q):
    body = "\n".join((q.get(k) or "") for k in ("stem", "options", "analysis"))
    if IMG_TAG in body:
        return "mislabel", [], None
    hits = qa.check_q(q)
    flags = [f for f, _, _ in hits]
    hard = [f for f in flags if f in DEL]
    fix = [f for f in flags if f in FIX]
    if hard:
        return "bad", hits, "DEL"
    if fix:
        return "bad", hits, "FIX"
    if any(f in WARN for f in flags):
        return "warn", hits, "WARN"
    return "pure", [], None


def main(apply=False):
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    con.row_factory = sqlite3.Row
    rows = con.execute("""
        select q.id, q.resource_id rid, q.seq, q.qtype, q.stem, q.options, q.answer,
               q.analysis, q.images, q.pickable, r.subject, r.ext
        from questions q
        join quality_flags f on f.qid=q.id
        left join resources r on r.id=q.resource_id
        where f.active=1 and f.flag='reparse_img'
    """).fetchall()

    out = []
    cnt = collections.Counter()
    by_bad = collections.Counter()
    for r in rows:
        q = {"id": r["id"], "resource_id": r["rid"], "seq": r["seq"], "qtype": r["qtype"],
             "stem": r["stem"] or "", "options": r["options"] or "", "answer": r["answer"] or "",
             "analysis": r["analysis"] or "", "images": r["images"] or "",
             "_subject": r["subject"] or ""}
        cls, hits, bucket = classify(q)
        pool = "pool" if r["pickable"] == 1 else "out"
        cnt[(cls, pool)] += 1
        if cls == "bad":
            for f, sev, _ in hits:
                by_bad[(bucket, f)] += 1
        out.append({"qid": r["id"], "rid": r["rid"], "pool": pool, "ext": r["ext"],
                    "class": cls, "bucket": bucket or "", "flags": ";".join(f for f, _, _ in hits),
                    "stem": (r["stem"] or "").replace("\n", " ")[:100]})

    print("复判总数", len(rows))
    for (cls, pool), n in sorted(cnt.items()):
        print(f"  {cls:8s} {pool:4s} {n}")
    print("结构坏分 flag:")
    for (b, f), n in sorted(by_bad.items()):
        print(f"  {b:4s} {f:20s} {n}")

    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    csv_path = os.path.join(EXPORT, f"img_rejudge_{stamp}.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.DictWriter(fp, fieldnames=["qid", "rid", "pool", "ext", "class", "bucket", "flags", "stem"])
        w.writeheader()
        w.writerows(out)
    print("清单", csv_path, len(out))
    con.close()


if __name__ == "__main__":
    main(apply="--apply" in sys.argv)
