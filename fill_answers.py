# -*- coding: utf-8 -*-
"""用题库里已有的同题答案，回填无答案题（D177 护栏版）。

同一道题在很多份卷子里重复出现，其中一部分卷子带答案；指纹一致就抄答案。
护栏（2026-12-06 全库复盘补的，见 题库检测规则.MD D177）：
  1. 选择题：副本答案是字母时，两边选项必须逐项完全一致，否则跳过（选项乱序/改选项会抄错）
  2. 多份副本答案必须一致，出现分歧整题跳过（例：#1260181 四份副本都只有「3」）
  3. 答案空/纯标点/含「见解析」「答案」/同时含 √ 和 ×/非英语 1–3 位纯字母 → 不抄
  4. 答案超过 120 字不抄（多半是整段解析）
每次写库都留 CSV 变更日志，可逐题回滚。

用法：python fill_answers.py dry   # 只看能补多少
      python fill_answers.py       # 真写（老师页那个按钮就是走这条）
"""
import collections
import csv
import json
import re
import sqlite3
import sys
import time

DB = r"E:\jin\netclass\data\app.db"
BACKUP = r"E:\jin\netclass\data\backup"

PUNCT = re.compile(r'^[．。、,，;；:：\-—－_()（）\[\]【】\s]+$')
LAT3 = re.compile(r'^[A-Za-z]{1,3}$')
LET = re.compile(r'^[A-Da-d][,，、\s]*$')


def opts(x):
    try:
        return [str(v).strip() for v in json.loads(x)] if x else []
    except Exception:
        return []


def answer_ok(a, qtype, subject):
    s = a.strip()
    if not s or PUNCT.match(s):
        return False
    if "见解析" in s or "答案" in s or s in {"略", "无", "解", "—", "-", "略。"}:
        return False
    if "√" in s and "×" in s:
        return False
    if qtype != "choice" and subject != "英语" and LAT3.match(s):
        return False
    return True


def main(dry=True):
    t0 = time.time()
    con = sqlite3.connect(DB)
    cur = con.cursor()
    q2fp = dict(cur.execute("select qid, fp from question_fp"))

    miss = collections.defaultdict(list)
    for qid, qt, qo, subj, rid, an, ans in cur.execute(
            "select q.id,q.qtype,q.options,r.subject,q.resource_id,q.analysis,q.answer "
            "from questions q join resources r on r.id=q.resource_id "
            "where coalesce(q.has_answer,0)=0"):
        fp = q2fp.get(qid)
        if fp:
            miss[fp].append((qid, qt, qo, subj, rid, an or "", ans or ""))
    tw = collections.defaultdict(list)
    for qid, tq, to, a, an in cur.execute(
            "select id, qtype, options, answer, analysis from questions where has_answer=1"):
        fp = q2fp.get(qid)
        if fp and a and a.strip() and fp in miss:
            tw[fp].append((qid, tq, to, a.strip(), an or ""))
    print("无答案题 %d 道，集中在 %d 种题面" % (sum(len(v) for v in miss.values()), len(miss)), flush=True)

    stat = collections.Counter()
    rows = []
    for fp, items in miss.items():
        cands = tw.get(fp)
        if not cands:
            continue
        for qid, qt, qo, subj, rid, olan, oans in items:
            qop = opts(qo) if qt == "choice" else None
            pool, mism = [], 0
            for tid, tq, to, a, an in cands:
                if qt == "choice" and LET.match(a) and opts(to) != qop:
                    mism += 1
                    continue
                if len(a) > 120:
                    continue
                if not answer_ok(a, qt, subj):
                    continue
                pool.append((a, an, tid))
            if not pool:
                stat["过滤后无合格副本" if mism == 0 else "选项不一致"] += 1
                continue
            if len({p[0] for p in pool}) > 1:
                stat["答案冲突"] += 1
                continue
            a, an, tid = pool[0]
            an2 = max((p[1] for p in pool), key=len)
            an2 = an2[:3000] if (an2 and not olan.strip()) else olan
            rows.append((qid, tid, oans, len(olan), a, len(an2 or ""), subj, qt, an2, rid))
            stat["可搬"] += 1

    print("可回填 %d 题 ｜ %s ｜ %.0fs" % (len(rows), dict(stat), time.time() - t0), flush=True)
    if dry:
        for r in rows[:5]:
            print("  样例 #%d ← #%d：%s" % (r[0], r[1], r[4][:40].replace("\n", " ")), flush=True)
        con.close()
        return
    if not rows:
        print("没有可回填的题。", flush=True)
        con.close()
        return

    ts = time.strftime("%Y%m%d_%H%M%S")
    log = "%s\\_twin_fill_%s.csv" % (BACKUP, ts)
    with open(log, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["qid", "src_qid", "old_answer", "old_analysis_len",
                    "new_answer", "new_analysis_len", "subject", "qtype"])
        for r in rows:
            w.writerow(r[:8])
    print("变更日志 -> %s" % log, flush=True)

    cur.executemany("update questions set answer=?, analysis=?, has_answer=1 where id=?",
                    [(r[4], r[8], r[0]) for r in rows])
    con.commit()
    print("已写入 %d 题" % len(rows), flush=True)

    rids = sorted({r[9] for r in rows})
    cur.execute("create temp table _agg as select resource_id, sum(has_answer=1) a "
                "from questions where resource_id in (%s) group by resource_id" % ",".join("?" * len(rids)), rids)
    cur.execute("update resources set answer_count=coalesce((select a from _agg x where x.resource_id=resources.id),0) "
                "where id in (%s)" % ",".join("?" * len(rids)), rids)
    con.commit()
    print("重算卷 %d 份" % len(rids), flush=True)
    print("库：题 %d ｜ 有答案 %d ｜ 无答案 %d" % (
        cur.execute("select count(*) from questions").fetchone()[0],
        cur.execute("select count(*) from questions where has_answer=1").fetchone()[0],
        cur.execute("select count(*) from questions where coalesce(has_answer,0)=0").fetchone()[0]), flush=True)
    con.close()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(dry=(len(sys.argv) > 1 and sys.argv[1] == "dry"))
