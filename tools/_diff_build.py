# -*- coding: utf-8 -*-
"""批量回填题级难度（D194）。干跑：python tools\\_diff_build.py；写库加 --write"""
import sys, os, json, sqlite3, time

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import diffscore

DB = r"E:\jin\netclass\data\app.db"
WRITE = "--write" in sys.argv

conn = sqlite3.connect(DB, timeout=120)
conn.row_factory = sqlite3.Row
conn.execute("PRAGMA busy_timeout=120000")

t0 = time.time()
# 卷级上下文：题数（卷内位置）、学段、学科（决定要不要打星）
meta = {}
for r in conn.execute("SELECT id, question_count, stage, subject FROM resources"):
    meta[r["id"]] = (max(int(r["question_count"] or 0), 1), r["stage"] or '初中',
                     diffscore.subj_scored(r["subject"]))
print("卷级上下文 %d 份，用时 %.1fs" % (len(meta), time.time() - t0))

# 第一遍：逐题打分 + 预判压轴需要的题面特征
recs = {}
t1 = time.time()
cur = conn.execute("""SELECT id, resource_id, seq, src_seq, qtype, stem, points, images, has_answer
                      FROM questions""")
n = 0
while True:
    batch = cur.fetchmany(20000)
    if not batch:
        break
    for q in batch:
        total, stage, subj_ok = meta.get(q["resource_id"], (20, '初中', False))
        if not subj_ok:
            # 非数理化：不打分、不打星、不标压轴
            recs[q["id"]] = (0.0, 0.0, 0, q["qtype"], q["has_answer"], q["resource_id"], stage, False)
            n += 1
            continue
        pos = max(0.0, min(1.0, float(q["src_seq"] or q["seq"] or 1) / total))
        try:
            kp_n = len(json.loads(q["points"] or "[]"))
        except Exception:
            kp_n = 0
        try:
            img_n = len(json.loads(q["images"] or "[]"))
        except Exception:
            img_n = 0
        stem = q["stem"] or ""
        sc = diffscore.score_of(q["qtype"], stem, kp_n, img_n, pos, stage)
        rich = diffscore.rich_of(stem, kp_n)
        recs[q["id"]] = (sc, pos, rich, q["qtype"], q["has_answer"], q["resource_id"], stage, True)
        n += 1
print("打分 %d 题，用时 %.1fs" % (n, time.time() - t1))

# 星级：按学段各切各的分位（小学生不能和高中生比）。分位只由数理化算，
# 否则语文/英语的大批 0 分会把阈值整体拉低，数理化的星跟着虚高。
t2 = time.time()
by_stage = {}
for qid, (sc, pos, rich, qt, ha, rid, stage, ok) in recs.items():
    if ok:
        by_stage.setdefault(stage, []).append(sc)
thr = {}
for stage, arr in by_stage.items():
    arr.sort()
    p = lambda x: arr[min(len(arr) - 1, int(len(arr) * x))]
    thr[stage] = (p(0.20), p(0.45), p(0.75), p(0.92))
    print("  %s %d 题  阈值 %.1f / %.1f / %.1f / %.1f" % (stage, len(arr), *thr[stage]))

# 压轴：每卷按分排序，取前 1/6 名次
per_rid = {}
for qid, (sc, pos, rich, qt, ha, rid, stage, ok) in recs.items():
    if ok and ha and qt in ('solve', 'calc', 'fill'):
        per_rid.setdefault(rid, []).append((sc, qid))
top = set()
for rid, arr in per_rid.items():
    arr.sort(reverse=True)
    keep = max(1, len(arr) // 6)
    for i, (sc, qid) in enumerate(arr):
        if i < keep:
            top.add(qid)

out = []
star_cnt = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
final_cnt = 0
for qid, (sc, pos, rich, qt, ha, rid, stage, ok) in recs.items():
    st = diffscore.star_of(sc, *thr[stage]) if ok else 0
    fin = diffscore.is_final(qt, rich, pos, qid in top, ha) if ok else 0
    if st:
        star_cnt[st] += 1
    final_cnt += fin
    out.append((qid, sc, st, fin))
print("分位/排序计算 %.1fs" % (time.time() - t2))

tot = float(len(out))
print("\n星级分布:")
for s in (1, 2, 3, 4, 5):
    print("  %s  %8d  %5.1f%%" % (diffscore.STAR_CN[s], star_cnt[s], star_cnt[s] * 100 / tot))
print("压轴标记: %d 道 (%.2f%%)" % (final_cnt, final_cnt * 100 / tot))

if not WRITE:
    print("\n干跑，未写库。抽样 14 条（含压轴判断）:")
    for r in conn.execute("""SELECT id, qtype, substr(stem,1,44) s,
             (SELECT stage FROM resources WHERE id=questions.resource_id) st
             FROM questions ORDER BY RANDOM() LIMIT 14"""):
        qid = r["id"]
        sc, pos, rich, qt, ha, rid, stage, ok = recs[qid]
        star = diffscore.star_of(sc, *thr[stage]) if ok else 0
        fin = diffscore.is_final(qt, rich, pos, qid in top, ha) if ok else 0
        print("  #%d %5.1f 星%d%s %-6s [%s] %s" % (qid, sc, star, ' 压轴' if fin else '    ', qt, stage, r["s"]))
    sys.exit(0)

t3 = time.time()
conn.execute("CREATE TEMP TABLE _ds(id INTEGER PRIMARY KEY, s REAL, st INTEGER, f INTEGER)")
conn.executemany("INSERT INTO _ds(id,s,st,f) VALUES(?,?,?,?)", out)
conn.execute("""UPDATE questions SET diff_score=d.s, diff_star=d.st, is_final=d.f
                FROM _ds d WHERE d.id = questions.id""")
# 阈值落库，给「解析入库当场打星」用（D196），保证两条路径口径一致
diffscore.save_thr(conn, thr)
conn.commit()
print("回写 %.1fs" % (time.time() - t3))
print("核对: 星", dict(conn.execute("SELECT diff_star, COUNT(*) FROM questions GROUP BY 1").fetchall()),
      "| 压轴", conn.execute("SELECT COUNT(*) FROM questions WHERE is_final=1").fetchone()[0],
      "| 未算", conn.execute("SELECT COUNT(*) FROM questions WHERE diff_star IS NULL").fetchone()[0])
print("总用时 %.1fs" % (time.time() - t0))
