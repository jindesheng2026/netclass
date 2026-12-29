# -*- coding: utf-8 -*-
"""答案卷反查回填：解析答案卷 → 题干指纹索引 → 补到配对的试卷无答案题上（题 id/题号不动）。
用法: python tools/_ansrev_run.py --limit 20            # dry
      python tools/_ansrev_run.py --limit 20 --write
      python tools/_ansrev_run.py --write --workers 8   # 全量
日志: data/_ansrev.log   明细: data/_ansrev_detail.jsonl
"""
import os, sys, csv, json, time, sqlite3, traceback
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
WRITE = "--write" in sys.argv
LIMIT = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0
MINHIT = float(sys.argv[sys.argv.index("--minhit") + 1]) if "--minhit" in sys.argv else 0.3
WORKERS = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 1


def parse_ans(rid):
    """子进程：解析答案卷，返回题干指纹索引（可序列化）"""
    import db, parser, answer_carry
    try:
        rec = dict(db.q1("SELECT * FROM resources WHERE id=?", (rid,)))
        if not rec or not os.path.exists(rec["path"]):
            return {"ans": rid, "ok": False, "msg": "源文件不存在", "idx": None, "nq": 0}
        status, qs, msg, quality = parser.parse_resource(rec)
        idx = answer_carry.index(qs)
        return {"ans": rid, "ok": True, "status": status, "msg": (msg or "")[:120],
                "idx": idx, "nq": len(qs), "nans": sum(1 for q in qs if q.get("answer"))}
    except Exception as e:
        return {"ans": rid, "ok": False, "msg": str(e)[:160], "tb": traceback.format_exc()[-300:], "idx": None, "nq": 0}


def main():
    import db, answer_carry
    pairs = list(csv.DictReader(open(r"data\export\答案反查_配对候选.csv", encoding="utf-8-sig")))
    if LIMIT:
        pairs = pairs[:LIMIT]
    print("候选对", len(pairs), "write" if WRITE else "dry", "minhit", MINHIT, flush=True)
    log = open(r"data\_ansrev.log", "a", encoding="utf-8")
    log.write("\n===== %s 对 %d write=%s =====\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), len(pairs), WRITE))
    det = open(r"data\_ansrev_detail.jsonl", "a", encoding="utf-8")
    conn = sqlite3.connect(r"data/app.db", timeout=60)
    conn.execute("PRAGMA journal_mode=WAL")

    def consume(res, p):
        std = int(p["std_rid"])
        if not res["ok"]:
            log.write("ans %s 解析失败 %s\n" % (p["ans_rid"], res["msg"]))
            return None
        idx = res["idx"]
        full = idx[0] if idx else {}
        before = db.qall("SELECT id, stem FROM questions WHERE resource_id=? "
                         "AND trim(coalesce(answer,''))=''", (std,))
        n, hits = answer_carry.backfill_conn(conn, std, idx, dry=not WRITE)
        noans = len(before)
        rate = (n / noans) if noans else 0
        take = n >= 5 or (n >= 3 and rate >= MINHIT)
        pairs = []
        if WRITE and take:
            conn.commit()
            n_ans = conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1",
                                 (std,)).fetchone()[0]
            conn.execute("UPDATE resources SET answer_count=?, parse_status="
                         "CASE WHEN parse_status='noanswer' AND ?>0 THEN 'parsed' ELSE parse_status END"
                         " WHERE id=?", (n_ans, n_ans, std))
            conn.commit()
            if hits:
                qmap = {h[0] for h in hits}
                for row in db.qall(
                        "SELECT id, answer, analysis FROM questions WHERE resource_id=? AND id IN (%s)"
                        % ",".join("?" * len(qmap)), (std, *sorted(qmap))):
                    pairs.append({"qid": row["id"], "ans": row["answer"]})
        else:
            conn.rollback()
        rec = {"ans": int(p["ans_rid"]), "std": std, "ans_q": res["nq"], "idx": len(full),
               "std_noans": noans, "hit": n, "rate": round(rate, 3), "take": take,
               "ans_name": p["ans_name"], "std_name": p["std_name"], "pairs": pairs}
        det.write(json.dumps(rec, ensure_ascii=False) + "\n")
        log.write("%s ans %-7s idx%-4d std %-7s 无答%-4d 命中%-4d %.0f%% %s\n"
                  % (time.strftime("%H:%M:%S"), p["ans_rid"], len(full), std, noans, n, rate * 100,
                     "TAKE" if take else "skip"))
        return rec

    stats = {"take": 0, "skip": 0, "fail": 0, "hit": 0}
    all_recs = []
    t0 = time.time()
    if WORKERS > 1:
        from concurrent.futures import ProcessPoolExecutor, as_completed
        with ProcessPoolExecutor(max_workers=WORKERS) as ex:
            futs = {ex.submit(parse_ans, int(p["ans_rid"])): p for p in pairs}
            for i, fu in enumerate(as_completed(futs), 1):
                p = futs[fu]
                try:
                    r = consume(fu.result(), p)
                except Exception as e:
                    log.write("ERR %s %s\n" % (p["ans_rid"], str(e)[:120]))
                    r = None
                stats["fail" if r is None else ("take" if r["take"] else "skip")] += 1
                if r:
                    stats["hit"] += r["hit"]
                    if r["take"]:
                        all_recs.append(r)
                if i % 20 == 0 or i == len(pairs):
                    log.flush()
                    print("  %d/%d %.0fs %s 补题 %d" % (i, len(pairs), time.time() - t0, stats, stats["hit"]), flush=True)
    else:
        for i, p in enumerate(pairs, 1):
            try:
                r = consume(parse_ans(int(p["ans_rid"])), p)
            except Exception as e:
                log.write("ERR %s %s\n" % (p["ans_rid"], str(e)[:120]))
                r = None
            stats["fail" if r is None else ("take" if r["take"] else "skip")] += 1
            if r:
                stats["hit"] += r["hit"]
                if r["take"]:
                    all_recs.append(r)
            if i % 10 == 0 or i == len(pairs):
                log.flush()
                print("  %d/%d %.0fs %s" % (i, len(pairs), time.time() - t0, stats), flush=True)
    log.write("合计 %s\n" % stats)
    log.close()
    det.close()
    if WRITE and all_recs:
        bp = r"data\backup\答案反查回填_%s.json" % time.strftime("%Y%m%d_%H%M%S")
        json.dump(all_recs, open(bp, "w", encoding="utf-8"), ensure_ascii=False)
        print("备份", bp, len(all_recs), "对")
    print("完成", stats, "%.0fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
