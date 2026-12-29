# -*- coding: utf-8 -*-
import sys, sqlite3, json, csv, datetime, os
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"
BK = r"E:\jin\netclass\data\backup"
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
os.makedirs(BK, exist_ok=True)

src = sqlite3.connect(DB)
dst = sqlite3.connect(os.path.join(BK, "_app_before_sysfix_%s.db" % ts))
src.backup(dst); dst.close()
print("库备份:", "_app_before_sysfix_%s.db" % ts)

src.row_factory = sqlite3.Row
dead = [dict(r) for r in src.execute(
    "select a.* from answers a left join questions q on q.id=a.question_id where q.id is null")]
qids = set()
for d in dead: qids.add(d['question_id'])
bq = src.execute("select id, qtype, stem, answer from questions where id in (%s)" %
                 ",".join(str(i) for i in qids)) if qids else []
print("悬空 answers:", len(dead), "涉及题号:", len(qids))

# 1) 悬空 answers 写 CSV + 删
if dead:
    p = os.path.join(BK, "_dead_answers_%s.csv" % ts)
    with open(p, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(dead[0].keys())); w.writeheader(); w.writerows(dead)
    print("悬空明细:", p)
    src.execute("delete from answers where id in (%s)" % ",".join(str(d['id']) for d in dead))
    src.commit()

# 2) ongoing 卷里剔除已删除的题，并按卷面分值重算总分
fixed = 0
for e in [dict(r) for r in src.execute("select * from exams where status='ongoing'")]:
    ids = json.loads(e['question_ids'] or '[]')
    alive = [i for i in ids if src.execute("select 1 from questions where id=?", (i,)).fetchone()]
    if len(alive) == len(ids):
        continue
    smap = {}
    try:
        smap = {int(k): float(v) for k, v in (json.loads(e['q_scores'] or '{}') or {}).items()}
    except Exception:
        smap = {}
    total = 0.0
    for i in alive:
        if i in smap:
            total += smap[i]
        else:
            row = src.execute("select score from questions where id=?", (i,)).fetchone()
            total += float(row[0] or 0) if row else 0.0
    src.execute("update exams set question_ids=?, total_score=? where id=?",
                (json.dumps(alive), round(total, 1), e['id']))
    fixed += 1
src.commit()
print("剔除死题的进行中卷:", fixed)

# 3) 超 24 小时未交 -> 已过期
n = src.execute("update exams set status='expired' where status='ongoing' "
                "and created_at < datetime('now','-1 day','localtime')").rowcount
src.commit()
print("标记过期:", n)

print("剩余: ongoing", src.execute("select count(*) from exams where status='ongoing'").fetchone()[0],
      "expired", src.execute("select count(*) from exams where status='expired'").fetchone()[0],
      "done", src.execute("select count(*) from exams where status='done'").fetchone()[0],
      "悬空 answers", src.execute("select count(*) from answers a left join questions q on q.id=a.question_id where q.id is null").fetchone()[0])
