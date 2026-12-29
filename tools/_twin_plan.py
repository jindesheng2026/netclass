# -*- coding: utf-8 -*-
"""① 同题副本搬答案——单轮扫描算候选（不写库）"""
import sqlite3, json, re, sys, csv, collections, time
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); cur = con.cursor()
t0 = time.time()
cur.execute("create temp table _miss as select q.id qid, f.fp, q.qtype qt, q.options qo, r.subject s from questions q join question_fp f on f.qid=q.id join resources r on r.id=q.resource_id where q.pickable=1 and q.has_answer=0")
cur.execute("create index ix_m on _miss(fp)")
print("缺答案且有指纹:", cur.execute("select count(*) from _miss").fetchone()[0], "%.0fs" % (time.time()-t0))
tw = collections.defaultdict(list)
for fp, tq, to, a, an, s in cur.execute("select f.fp, q.qtype, q.options, q.answer, q.analysis, r.subject from question_fp f join questions q on q.id=f.qid join resources r on r.id=q.resource_id where q.has_answer=1 and f.fp in (select fp from _miss)"):
    if a and a.strip():
        tw[fp].append((tq, to, a.strip(), an or "", s))
print("有答案副本 fp:", len(tw), " 行:", sum(len(v) for v in tw.values()), "%.0fs" % (time.time()-t0))
bad = {"略","见解析","无","-","—","解","答案","略。","见解析。",""}
LET = re.compile(r'^[A-Da-d][,，、\s]*$')
def opts(x):
    try: return [str(v).strip() for v in json.loads(x)] if x else []
    except Exception: return []
stat = collections.Counter(); out = []
for qid, fp, qt, qo, s in cur.execute("select qid, fp, qt, qo, s from _miss"):
    cands = tw.get(fp)
    if not cands: stat["无副本"] += 1; continue
    qop = opts(qo) if qt == "choice" else None
    pool = []
    for tq, to, a, an, ts in cands:
        if qt == "choice" and LET.match(a):
            if opts(to) != qop: stat["选项不同跳过"] += 1; continue
        if a in bad or len(a) > 120: stat["空或过长"] += 1; continue
        pool.append((a, an))
    if not pool: continue
    if len({p[0] for p in pool}) > 1: stat["答案冲突"] += 1; continue
    a = pool[0][0]; an = max((p[1] for p in pool), key=len)
    if len(an) > 3000: an = ""
    stat["可搬"] += 1
    out.append([qid, s, qt, a, len(an), len(cands)])
print("统计:", dict(stat), "%.0fs" % (time.time()-t0))
p = r"E:\jin\netclass\data\export\同题搬答案_候选_20261206.csv"
with open(p, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["qid","subject","qtype","answer","analysis_len","twins"]); w.writerows(out)
print("最终可搬 %d -> %s" % (len(out), p))
import random
random.seed(11)
for x in random.sample(out, min(8, len(out))):
    r = cur.execute("select stem from questions where id=?", (x[0],)).fetchone()
    print("  #%s %s %s 答=%s | %s" % (x[0], x[1], x[2], x[3][:24], (r[0] or "")[:38].replace("\n"," ")))
