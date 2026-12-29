"""化学试卷试解析：给定文件列表，登记 resources → 解析 → 入库，打印结果。
用法: python tools/chem_trial.py <文件或目录> [...]   [--dry]
"""
import os, sys, re, json, time, sqlite3

ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
import catalog, db, parser, ingest

DRY = "--dry" in sys.argv
paths = [a for a in sys.argv[1:] if not a.startswith("--")]
files = []
for p in paths:
    if os.path.isdir(p):
        for r, ds, fs in os.walk(p):
            for f in fs:
                if f.lower().endswith((".pdf", ".docx", ".doc")):
                    files.append(os.path.join(r, f))
    else:
        files.append(p)

print("待试解析 %d 份" % len(files))
res = []
for p in files:
    name = os.path.basename(p)
    parts = os.path.dirname(p).split(os.sep)[-3:]
    try:
        inf = catalog.infer(parts, name)
    except Exception:
        inf = ("初中", "九年级", "化学", "单元测试", "", "", "")
    stage, grade, subject, cat = inf[0], inf[1], inf[2] or "化学", inf[3]
    if DRY:
        print("  [dry]", name, "->", stage, grade, subject, cat)
        continue
    row = db.q1("select id from resources where path=?", (p,))
    if row:
        rid = row["id"]
    else:
        rid = db.execute("""insert into resources
            (path,name,ext,size,mtime,stage,grade,subject,category,is_exam,parse_status,question_count,answer_count)
            values (?,?,?,?,?,?,?,?,?,1,'pending',0,0)""",
            (p, name, os.path.splitext(name)[1].lower(), os.path.getsize(p),
             os.path.getmtime(p), stage, grade, subject, cat))
    r = dict(db.q1("SELECT * FROM resources WHERE id=?", (rid,)))
    t0 = time.time()
    st, qs, msg, qu = parser.parse_resource(r)
    ingest.save_questions(rid, qs, st, msg, qu or 0, ingest._difficulty(name))
    n_ans = sum(1 for q in qs if q.get("has_answer"))
    res.append({"id": rid, "name": name, "status": st, "nq": len(qs), "nans": n_ans,
                "quality": qu, "sec": round(time.time() - t0, 1), "msg": msg})
    print("  #%d %-40s %-8s 题%-3d 答案%-3d 质量%-3s %5.1fs | %s"
          % (rid, name[:40], st, len(qs), n_ans, qu, time.time() - t0, (msg or "")[:60]), flush=True)

if not DRY and res:
    print("\n合计 卷%d 题%d 答案%d 平均质量%.1f"
          % (len(res), sum(x["nq"] for x in res), sum(x["nans"] for x in res),
             sum(x["quality"] or 0 for x in res) / max(1, len(res))))
    json.dump(res, open(r"data/chem_trial.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
