# -*- coding: utf-8 -*-
"""重建答案反查的逐题明细（只读重算，不写库）：对已回填的 1,047 对重新解析答案卷，
按题干指纹算出 qid -> 答案，落 CSV 供核对与回滚。
用法: python tools/_ansrev_map.py [--workers 8]
"""
import os, sys, json, csv, glob, time, sqlite3
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
WORKERS = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 8


def parse_ans(rid):
    import db, parser, answer_carry
    try:
        rec = dict(db.q1("SELECT * FROM resources WHERE id=?", (rid,)))
        if not rec or not os.path.exists(rec["path"]):
            return {"ans": rid, "ok": False, "idx": None}
        status, qs, msg, quality = parser.parse_resource(rec)
        return {"ans": rid, "ok": True, "idx": answer_carry.index(qs)}
    except Exception as e:
        return {"ans": rid, "ok": False, "idx": None, "msg": str(e)[:120]}


def main():
    import db, answer_carry
    pairs = []
    for p in sorted(glob.glob(r"data\backup\答案反查回填_*.json")):
        for r in json.load(open(p, encoding="utf-8")):
            pairs.append({"ans": r["ans"], "std": r["std"], "ans_name": r["ans_name"], "std_name": r["std_name"]})
    seen = set()
    uniq = []
    for p in pairs:
        if p["std"] in seen:
            continue
        seen.add(p["std"])
        uniq.append(p)
    print("重建明细：对", len(pairs), "去重后试卷卷", len(uniq), flush=True)

    conn = sqlite3.connect(r"data/app.db", timeout=60)
    conn.row_factory = None
    rows = []
    t0 = time.time()
    from concurrent.futures import ProcessPoolExecutor, as_completed
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(parse_ans, p["ans"]): p for p in uniq}
        for i, fu in enumerate(as_completed(futs), 1):
            p = futs[fu]
            res = fu.result()
            if not res["ok"] or not res["idx"]:
                continue
            full, head = res["idx"]
            std = p["std"]
            qs = conn.execute("SELECT id, seq, stem, answer FROM questions WHERE resource_id=?", (std,)).fetchall()
            for qid, seq, stem, cur in qs:
                k = answer_carry.key(stem)
                v = full.get(k) if k else None
                if not v:
                    continue
                rows.append([std, (p["std_name"] or "").replace("\n", " ")[:70], p["ans"],
                             (p["ans_name"] or "").replace("\n", " ")[:70], qid, seq,
                             (v[0] or "").replace("\n", " "), 1 if cur else 0])
            if i % 100 == 0:
                print("  %d/%d %.0fs 明细 %d" % (i, len(uniq), time.time() - t0, len(rows)), flush=True)
    with open(r"data\export\答案反查_明细_raw.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["试卷rid", "试卷名", "答案卷rid", "答案卷名", "题目id", "seq", "答案卷给出的答案", "库里已有答案"])
        w.writerows(rows)
    print("明细", len(rows), "条，涉及试卷", len({r[0] for r in rows}), "%.0fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
