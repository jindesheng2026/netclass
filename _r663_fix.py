# -*- coding: utf-8 -*-
"""rid731663 整卷重解析落库：按「题型内题号」重配对答案，保留原 id（能对上就复用）

背景：这卷 PDF = 学生版 p1-6（5 个题型各从 1 编号）+ 解析版 p7-21（同样 5 题型各从 1 编号）。
旧解析按「全局题号」取答案，导致题型间串题（seq8/9/10/11/13 都拿到题型五第 8 题的
「2（x+x+15）＝210」）。本脚本按 (题型序号, 题内序号) 精确配对，答案与解析都取解析版同位置。
"""
import sys, re, json, argparse, difflib
sys.path.insert(0, r"E:\jin\netclass")
import db

RID = 731663
PLAN = r"E:\jin\netclass\data\export\_r663_plan.json"
ap = argparse.ArgumentParser()
ap.add_argument("--apply", action="store_true")
A = ap.parse_args()

plan = json.load(open(PLAN, encoding="utf-8"))
rows = db.qall("select id,seq,stem,pickable from questions where resource_id=? order by id", (RID,))


def N(s):
    return re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]", "", s or "")


targets = []
for p in plan:
    nb = N(p["stem"])[:60]
    best, bs = None, 0
    for r in rows:
        rt = difflib.SequenceMatcher(None, nb, N(r["stem"])[:60]).ratio()
        if rt > bs:
            bs, best = rt, r
    targets.append((p, best, bs))

used = []
for p, best, bs in targets:
    act = "INSERT"
    if best is not None and bs > 0.93 and best["id"] not in used:
        act = "UPDATE id=%s" % best["id"]
        used.append(best["id"])
    print("%2d S%d-%-2d %-6s %-16s 相似%.2f ans=%-12s anl=%d字"
          % (p["idx"], p["sec"], p["no"], p["qtype"], act, bs, (p["new_ans"] or "")[:10], p["anl_len"]))
rest = [r for r in rows if r["id"] not in used]
print("未复用旧行（出池）:", [(r["id"], r["seq"], r["pickable"]) for r in rest])
print("合计：UPDATE %d，INSERT %d，出池 %d" % (len(used), len(plan) - len(used), len(rest)))

if not A:
    print("\n[dry] 未写库；加 --apply 执行")
    sys.exit()


def prep(p):
    opts = p["options"]
    opts = json.dumps(opts, ensure_ascii=False) if not isinstance(opts, str) else opts
    imgs = p["images"]
    imgs = json.dumps(imgs, ensure_ascii=False) if not isinstance(imgs, str) else imgs
    ans = p["new_ans"] or ""
    anl = p["anl"] or ""
    return p["stem"], opts, imgs, ans, anl, (1 if (ans or anl) else 0)


with db.db() as conn:
    c = conn.cursor()
    c.execute("PRAGMA busy_timeout=900000")
    c.execute("drop table if exists _r731663_bak")
    c.execute("create table _r731663_bak as select * from questions where resource_id=?", (RID,))
    nbak = c.execute("select count(*) from _r731663_bak").fetchone()[0]
    used, nins = [], 0
    for p, best, bs in targets:
        stem, opts, imgs, ans, anl, ha = prep(p)
        if best is not None and bs > 0.93 and best["id"] not in used:
            c.execute("""update questions set seq=?, qtype=?, stem=?, options=?, answer=?, analysis=?,
                         images=?, has_answer=?, pickable=1, opts_bad=0, txt_bad=0, txt_reason=NULL where id=?""",
                      (p["idx"], p["qtype"], stem, opts, ans, anl, imgs, ha, best["id"]))
            used.append(best["id"])
        else:
            c.execute("""insert into questions(resource_id,seq,qtype,stem,options,answer,analysis,
                         images,has_answer,pickable,score,difficulty,src_seq)
                         values(?,?,?,?,?,?,?,?,?,1,2,'中',?)""",
                      (RID, p["idx"], p["qtype"], stem, opts, ans, anl, imgs, ha, p["idx"]))
            nins += 1
    nout = 0
    for r in rows:
        if r["id"] not in used:
            c.execute("update questions set pickable=0, txt_bad=1, txt_reason=? where id=?",
                      ("整卷重解析：重复/错位旧行", r["id"]))
            nout += 1
    na = c.execute("select count(*) from questions where resource_id=? and pickable=1", (RID,)).fetchone()[0]
    nha = c.execute("select count(*) from questions where resource_id=? and pickable=1 and has_answer=1", (RID,)).fetchone()[0]
    c.execute("update resources set question_count=?, answer_count=?, parse_msg=? where id=?",
              (na, nha, "整卷重解析：按题型内题号配对答案，40题", RID))
print("备份 _r731663_bak %d 行" % nbak)
print("落库：更新 %d，新增 %d，出池 %d；当前 pickable=%d 有答案=%d" % (len(used), nins, nout, na, nha))
