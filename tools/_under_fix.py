# -*- coding: utf-8 -*-
"""欠切卷重解：按 欠切_汇总.csv 的 reparse_ok 名单重解析并写库（多进程解析 + 主进程写库）
用法:
  python tools/_under_fix.py --ids 737454,737130      # 试跑（默认 dry，单进程）
  python tools/_under_fix.py --write --workers 10      # 全量写库
  python tools/_under_fix.py --write --limit 20
备份：data/backup/欠切重解_旧题_<时间>.json（按批）
日志：data/_under_fix.log
"""
import os, sys, json, csv, time, sqlite3, traceback
ROOT = r"E:\jin\netclass"
os.chdir(ROOT)
sys.path.insert(0, ROOT)

WRITE = "--write" in sys.argv
LIMIT = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0
IDS = sys.argv[sys.argv.index("--ids") + 1].split(",") if "--ids" in sys.argv else None
WORKERS = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 1


def parse_one(rid):
    import db, parser
    try:
        rec = dict(db.q1("SELECT * FROM resources WHERE id=?", (rid,)))
        if not rec:
            return {"rid": rid, "status": "failed", "qs": [], "msg": "无此卷", "quality": 0, "name": ""}
        status, qs, msg, quality = parser.parse_resource(rec)
        return {"rid": rid, "status": status, "qs": qs, "msg": (msg or "")[:300],
                "quality": quality or 0, "name": rec.get("name") or ""}
    except Exception as e:
        return {"rid": rid, "status": "error", "qs": [], "msg": str(e)[:300], "quality": 0,
                "name": "", "tb": traceback.format_exc()[-400:]}


def main():
    import db, ingest
    rows = [r for r in csv.DictReader(open(r"data\export\欠切_汇总.csv", encoding="utf-8-sig"))
            if r["verdict"] == "reparse_ok"]
    if IDS:
        keep = set(IDS)
        rows = [r for r in rows if r["rid"] in keep]
    if LIMIT:
        rows = rows[:LIMIT]
    ids = [int(r["rid"]) for r in rows]
    print("待重解:", len(ids), "写库" if WRITE else "干跑", "workers", WORKERS, flush=True)

    log = open(r"data\_under_fix.log", "a", encoding="utf-8")
    log.write("\n===== %s  待重解 %d 卷 write=%s w=%d =====\n"
              % (time.strftime("%Y-%m-%d %H:%M:%S"), len(ids), WRITE, WORKERS))
    t0 = time.time()
    stat = {"up": 0, "same": 0, "down": 0, "err": 0, "gate0": 0}
    q_before = q_after = a_before = a_after = 0
    bak = []
    bp = r"data\backup\欠切重解_旧题_%s.json" % time.strftime("%Y%m%d_%H%M%S")

    def consume(res):
        nonlocal q_before, q_after, a_before, a_after
        rid = res["rid"]
        old = [dict(x) for x in db.qall(
            "SELECT id,seq,src_seq,qtype,stem,options,answer,analysis,points,score,difficulty,images,has_answer"
            " FROM questions WHERE resource_id=?", (rid,))]
        q_before += len(old)
        a_before += sum(1 for x in old if x["has_answer"])
        qs = res["qs"]
        nq = len(qs)
        na = sum(1 for q in qs if q.get("has_answer"))
        if res["status"] in ("error",):
            stat["err"] += 1
            log.write("%s ERR %s\n%s\n" % (rid, res["msg"], res.get("tb", "")))
            return
        if WRITE:
            try:
                ingest.save_questions(rid, qs, res["status"], res["msg"], res["quality"],
                                      ingest._difficulty(res["name"]), force=True)
                bak.append({"rid": rid, "name": res["name"], "old_questions": old})
            except Exception as e:
                stat["err"] += 1
                log.write("%s WRITEFAIL %s\n" % (rid, str(e)[:200]))
                log.write(traceback.format_exc()[-400:] + "\n")
                return
        q_after += nq
        a_after += na
        if nq > len(old):
            stat["up"] += 1
        elif nq < len(old):
            stat["down"] += 1
        else:
            stat["same"] += 1
        if nq == 0:
            stat["gate0"] += 1
        log.write("%s 旧%d/%d 新%d/%d %s %s\n" % (rid, len(old), sum(1 for x in old if x["has_answer"]),
                                                 nq, na, res["status"], "" if WRITE else "(dry)"))

    if WORKERS > 1:
        from concurrent.futures import ProcessPoolExecutor, as_completed
        with ProcessPoolExecutor(max_workers=WORKERS) as ex:
            futs = {ex.submit(parse_one, rid): rid for rid in ids}
            for n, fu in enumerate(as_completed(futs), 1):
                try:
                    consume(fu.result())
                except Exception as e:
                    stat["err"] += 1
                    log.write("%s FUT %s\n" % (futs[fu], str(e)[:200]))
                if n % 20 == 0 or n == len(ids):
                    log.flush()
                    print("  %d/%d %.0fs %s | 旧题 %d 新题 %d" % (n, len(ids), time.time() - t0, stat,
                          q_before, q_after), flush=True)
    else:
        for n, rid in enumerate(ids, 1):
            consume(parse_one(rid))
            if n % 10 == 0 or n == len(ids):
                log.flush()
                print("  %d/%d %.0fs %s | 旧题 %d 新题 %d" % (n, len(ids), time.time() - t0, stat,
                      q_before, q_after), flush=True)

    log.write("完成 %s 旧题%d->%d 旧答%d->%d\n" % (stat, q_before, q_after, a_before, a_after))
    log.close()
    if WRITE and bak:
        json.dump(bak, open(bp, "w", encoding="utf-8"), ensure_ascii=False)
        print("备份:", bp, len(bak), "卷")
    print("完成", stat, "| 旧题 %d -> 新题 %d | 旧答案 %d -> 新答案 %d | %.0fs"
          % (q_before, q_after, a_before, a_after, time.time() - t0))


if __name__ == "__main__":
    main()
