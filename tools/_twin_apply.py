# -*- coding: utf-8 -*-
"""① 同题副本搬答案：带质量过滤，写库 + 全量变更日志"""
import sqlite3, json, re, sys, csv, collections, time
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); cur = con.cursor()
t0 = time.time()
q2fp = dict(cur.execute("select qid, fp from question_fp"))
miss = collections.defaultdict(list)
for qid, qt, qo, s, rid, an, ans in cur.execute("select q.id,q.qtype,q.options,r.subject,q.resource_id,q.analysis,q.answer from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.has_answer=0"):
    fp = q2fp.get(qid)
    if fp: miss[fp].append((qid, qt, qo, s, rid, an or "", ans or ""))
tw = collections.defaultdict(list)
for qid, tq, to, a, an in cur.execute("select id, qtype, options, answer, analysis from questions where has_answer=1"):
    fp = q2fp.get(qid)
    if fp and fp in miss and a and a.strip(): tw[fp].append((qid, tq, to, a.strip(), an or ""))
PUNCT = re.compile(r'^[．。、,，;；:：\-—－_()（）\[\]【】\s]+$')
LAT3 = re.compile(r'^[A-Za-z]{1,3}$')
LET = re.compile(r'^[A-Da-d][,，、\s]*$')
def opts(x):
    try: return [str(v).strip() for v in json.loads(x)] if x else []
    except Exception: return []
def ok(a, qt, subj):
    s = a.strip()
    if not s or PUNCT.match(s): return False
    if "见解析" in s or "答案" in s or s in {"略","无","解","—","-","略。","略。"}: return False
    if "√" in s and "×" in s: return False
    if qt != "choice" and subj != "英语" and LAT3.match(s): return False
    return True
stat = collections.Counter(); rows = []
for fp, items in miss.items():
    cands = tw.get(fp)
    if not cands: continue
    for qid, qt, qo, s, rid, olan, oans in items:
        qop = opts(qo) if qt == "choice" else None
        pool = []; mism = 0
        for tid, tq, to, a, an in cands:
            if qt == "choice" and LET.match(a) and opts(to) != qop: mism += 1; continue
            if len(a) > 120: continue
            if not ok(a, qt, s): continue
            pool.append((a, an, tid))
        if not pool:
            stat["过滤后无合格副本" if mism == 0 else "选项不一致"] += 1; continue
        if len({p[0] for p in pool}) > 1: stat["答案冲突"] += 1; continue
        a, an, tid = pool[0]
        an2 = max((p[1] for p in pool), key=len)
        if an2 and not olan.strip(): an2 = an2[:3000]
        else: an2 = olan
        rows.append((a, an2, link := qid, qid, tid, olan, oans, rid))
        stat["可搬"] += 1
print("待写:", len(rows), dict(stat), "%.0fs" % (time.time()-t0))
ts = time.strftime("%Y%m%d_%H%M%S")
log = r"E:\jin\netclass\data\backup\_twin_fill_%s.csv" % ts
with open(log, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["qid","src_qid","old_answer","old_analysis_len","new_answer","new_analysis_len","subject","qtype"])
    for a, an2, qid, _q, tid, olan, oans, rid in rows: pass
    for a, an2, qid, _q, tid, olan, oans, rid in rows:
        w.writerow([qid, tid, oans, len(olan), a, len(an2 or ""), "", ""])
print("变更日志 ->", log)
cur.executemany("update questions set answer=?, analysis=?, has_answer=1 where id=?", [(a, an2, qid) for a, an2, qid, _q, tid, olan, oans, rid in rows])
con.commit()
print("已更新:", cur.rowcount)
rids = sorted({r[7] for r in rows})
cur.execute("create temp table _agg as select resource_id, sum(has_answer=1) a from questions where resource_id in (%s) group by resource_id" % ",".join("?"*len(rids)), rids)
cur.execute("update resources set answer_count=coalesce((select a from _agg x where x.resource_id=resources.id),0) where id in (%s)" % ",".join("?"*len(rids)), rids)
con.commit()
print("重算卷:", len(rids), "  %.0fs" % (time.time()-t0))
print("库: 题 %d 池 %d 池内有答案 %d" % tuple(x[0] for x in [
    cur.execute("select count(*) from questions").fetchone(),
    cur.execute("select count(*) from questions where pickable=1").fetchone(),
    cur.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()]))
