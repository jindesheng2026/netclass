# -*- coding: utf-8 -*-
"""D427：标记「答案字段是整卷答案」的 fill 题分流——多小问/证明类归 solve，其余出池"""
import sqlite3, re, sys, json, os, time

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
MULTI = re.compile(r"（[2-9]）|\([2-9]\)|证明|理由如下|解：|如图\s*[23]|第\s*[2-9]\s*问|分别求|∵|∴")


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(DB); con.execute("PRAGMA busy_timeout=900000")
    rows = con.execute("""select id, resource_id, qtype, has_answer, pickable, answer
                          from questions where txt_reason='答案字段是整卷答案'""").fetchall()
    print("候选", len(rows))
    tosolve, dump = [], []
    for qid, rid, qt, ha, pk, ans in rows:
        if qt == "solve":
            tosolve.append((qid, rid, qt, ans[:50], "已是solve"))
            continue
        n = len(MULTI.findall(ans or ""))
        (tosolve if n >= 2 else dump).append((qid, rid, qt, (ans or "")[:50], "多小问证据%d处" % n))
    print("归 solve", len(tosolve), "｜出池", len(dump))
    for x in tosolve[:5]: print("S", x[0], x[2], x[4], "|", x[3][:40])
    for x in dump[:5]: print("D", x[0], x[2], x[4], "|", x[3][:40])
    fp = os.path.join(EXP, "整卷答案分流_%s.json" % time.strftime("%Y%m%d_%H%M%S"))
    json.dump({"tosolve": tosolve, "dump": dump}, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("台账", fp)
    if apply:
        con.execute("create table if not exists _d427_qtype_bak (id integer primary key, qtype text, has_answer int, pickable int, txt_bad int, txt_reason text)")
        ids = [(x[0],) for x in tosolve] + [(x[0],) for x in dump]
        bak = []
        for (qid,) in ids:
            r = con.execute("select qtype, has_answer, pickable, txt_bad, txt_reason from questions where id=?", (qid,)).fetchone()
            bak.append((qid,) + r)
        con.executemany("insert or replace into _d427_qtype_bak values (?,?,?,?,?,?)", bak)
        con.executemany("update questions set qtype='solve', has_answer=1, txt_bad=0, txt_reason='' where id=?",
                        [(x[0],) for x in tosolve if x[2] != "solve"])
        con.executemany("""update questions set pickable=0, txt_bad=1, txt_reason='答案字段是整卷答案(无法判分)'
                            where id=?""", [(x[0],) for x in dump])
        con.commit(); print("已归 solve", len([x for x in tosolve if x[2] != 'solve']), "｜已出池", len(dump))


if __name__ == "__main__":
    main()
