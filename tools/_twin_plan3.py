# -*- coding: utf-8 -*-
"""① 同题副本搬答案：先把 qid->fp 全量读进内存，再做两次顺序扫描（避开无索引 join）"""
import sqlite3, json, re, sys, csv, collections, time
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); cur = con.cursor()
t0 = time.time()
q2fp = dict(cur.execute("select qid, fp from question_fp"))
print("指纹 %d 条  %.0fs" % (len(q2fp), time.time()-t0))
miss = collections.defaultdict(list)
n = 0
for qid, qt, qo, s in cur.execute("select q.id, q.qtype, q.options, r.subject from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.has_answer=0"):
    fp = q2fp.get(qid)
    if fp:
        miss[fp].append((qid, qt, qo, s)); n += 1
print("缺答案且有指纹 %d 题 / %d 指纹  %.0fs" % (n, len(miss), time.time()-t0))
tw = collections.defaultdict(list)
for qid, tq, to, a, an in cur.execute("select id, qtype, options, answer, analysis from questions where has_answer=1"):
    fp = q2fp.get(qid)
    if fp and fp in miss and a and a.strip():
        tw[fp].append((tq, to, a.strip(), an or ""))
print("有答案副本 %d 指纹 / %d 行  %.0fs" % (len(tw), sum(len(v) for v in tw.values()), time.time()-t0))
bad = {"略","见解析","无","-","—","解","答案","略。","见解析。",""}
LET = re.compile(r'^[A-Da-d][,，、\s]*$')
def opts(x):
    try: return [str(v).strip() for v in json.loads(x)] if x else []
    except Exception: return []
stat = collections.Counter(); out = []
for fp, items in miss.items():
    cands = tw.get(fp)
    if not cands:
        stat["无副本"] += len(items); continue
    for qid, qt, qo, s in items:
        qop = opts(qo) if qt == "choice" else None
        pool = []; mism = 0
        for tq, to, a, an in cands:
            if qt == "choice" and LET.match(a) and opts(to) != qop:
                mism += 1; continue
            if a in bad or len(a) > 120: continue
            pool.append((a, an))
        if not pool:
            stat["选项不一致" if mism else "空或过长"] += 1; continue
        if len({p[0] for p in pool}) > 1:
            stat["答案冲突"] += 1; continue
        a = pool[0][0]; an = max((p[1] for p in pool), key=len)
        if len(an) > 3000: an = ""
        stat["可搬"] += 1
        out.append([qid, s, qt, a, an])
print("统计:", dict(stat), "%.0fs" % (time.time()-t0))
p = r"E:\jin\netclass\data\export\同题搬答案_候选_20261206.csv"
with open(p, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["qid","subject","qtype","answer","analysis"]); w.writerows(out)
print("可搬 %d -> %s  %.0fs" % (len(out), p, time.time()-t0))
import random
random.seed(5)
for x in random.sample(out, min(12, len(out))):
    print("  #%s %s %s 答=%s" % (x[0], x[1], x[2], str(x[3])[:30]))
