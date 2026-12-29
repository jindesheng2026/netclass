"""化学学科全量解析入库（2026-12-04）。

顺序：①pending/failed 先救 ②noanswer 复核 ③已 parsed 的用新解析器（上下标归位）重跑。
断点续跑：每卷处理完追加 data/chem_bulk_done.txt，重跑自动跳过。
用法: python tools/chem_bulk.py [--phase 1|2|3|all] [--limit N]
"""
import os, sys, json, time, sqlite3, datetime

ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
import db, parser, ingest

DONE = os.path.join(ROOT, "data", "chem_bulk_done.txt")
LOG = os.path.join(ROOT, "data", "chem_bulk.jsonl")
PHASE = "all"
LIMIT = 0
if "--phase" in sys.argv:
    PHASE = sys.argv[sys.argv.index("--phase") + 1]
if "--limit" in sys.argv:
    LIMIT = int(sys.argv[sys.argv.index("--limit") + 1])

done = set()
if os.path.exists(DONE):
    with open(DONE, encoding="utf-8") as f:
        done = set(int(x) for x in f.read().split() if x.strip())
print("已完成 %d 卷，继续" % len(done), flush=True)

PH = {
    "1": ("parse_status in ('pending','failed')", "救回 pending/failed"),
    "2": ("parse_status='noanswer'", "复核 noanswer"),
    "3": ("parse_status='parsed'", "重解析已入库"),
}
order = ["1", "2", "3"] if PHASE == "all" else [PHASE]

rows = []
for ph in order:
    where, label = PH[ph]
    rs = db.qall("""select * from resources where subject='化学' and ext in ('.pdf','.docx','.doc')
        and dup_of is null and """ + where + " order by id")
    print("阶段%s %s：%d 卷" % (ph, label, len(rs)), flush=True)
    rows += [(ph, r) for r in rs]
if LIMIT:
    rows = rows[:LIMIT]

t_all = time.time()
stat = {"ok": 0, "fail": 0, "skip": 0, "nq": 0, "nans": 0, "sec": 0.0}
fout = open(LOG, "a", encoding="utf-8")
fdone = open(DONE, "a", encoding="utf-8")
for i, (ph, r) in enumerate(rows, 1):
    rid = r["id"]
    if rid in done:
        stat["skip"] += 1
        continue
    path = r["path"]
    if not os.path.exists(path):
        stat["fail"] += 1
        fout.write(json.dumps({"rid": rid, "st": "missing", "name": r["name"]}, ensure_ascii=False) + "\n")
        fout.flush(); fdone.write("%d\n" % rid); fdone.flush(); done.add(rid)
        continue
    t0 = time.time()
    try:
        st, qs, msg, qu = parser.parse_resource(dict(r))
        ingest.save_questions(rid, qs, st, msg, qu or 0, ingest._difficulty(r["name"]))
        nans = sum(1 for q in qs if q.get("has_answer"))
        sec = time.time() - t0
        stat["nq"] += len(qs); stat["nans"] += nans; stat["sec"] += sec
        if qs:
            stat["ok"] += 1
        else:
            stat["fail"] += 1
        rec = {"rid": rid, "ph": ph, "st": st, "nq": len(qs), "nans": nans, "q": qu,
               "sec": round(sec, 1), "msg": (msg or "")[:80], "name": r["name"][:50]}
        fout.write(json.dumps(rec, ensure_ascii=False) + "\n"); fout.flush()
        if i % 20 == 0:
            print("[%d/%d] #%d %s 题%d 答案%d %s 均%.1fs/卷"
                  % (i, len(rows), rid, st, len(qs), nans, r["name"][:26], stat["sec"] / max(i - stat["skip"], 1)),
                  flush=True)
    except Exception as e:
        stat["fail"] += 1
        fout.write(json.dumps({"rid": rid, "st": "error", "err": str(e)[:120], "name": r["name"][:50]},
                              ensure_ascii=False) + "\n"); fout.flush()
        print("  ! #%d %s 异常 %s" % (rid, r["name"][:30], str(e)[:70]), flush=True)
    fdone.write("%d\n" % rid); fdone.flush(); done.add(rid)
fout.close(); fdone.close()

print("\n==== 完成 ====")
print("卷 %d（成功 %d / 失败 %d / 跳过 %d），题 %d，答案 %d，用时 %.0f 分"
      % (len(rows), stat["ok"], stat["fail"], stat["skip"], stat["nq"], stat["nans"],
         (time.time() - t_all) / 60))
