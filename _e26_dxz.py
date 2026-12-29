# -*- coding: utf-8 -*-
"""D421 故选 vs 答案 不符：只改「解析明确否掉旧答案字母 + 明确肯定故选字母 + 无第三个字母被判正确」的题"""
import sqlite3, re, sys, json, time
DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
MAT = re.compile(r"(据此完成|下面小题|阅读下列|阅读材料|完成下列各题|回答下列|根据材料)")
OK = re.compile(r"([A-H])\s*(?:项|选项)?\s*(?:是|为|是)?\s*(?:正确|正确的|符合题意|说法正确)")
BAD = re.compile(r"([A-H])\s*(?:项|选项)?\s*(?:是|为|是)?\s*(?:错误|不正确|不符合|不对)")


def judge(an):
    ok = {m.group(1) for m in OK.finditer(an)}
    bad = {m.group(1) for m in BAD.finditer(an)}
    return ok, bad


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(DB)
    con.execute("PRAGMA busy_timeout=900000")
    rows = con.execute("select id,qtype,answer,analysis,stem from questions where qtype='choice' and analysis like '%故选%'").fetchall()
    fix, queue = [], []
    for qid, t, a, an, st in rows:
        ms = re.findall(r"故选\s*[:：]?\s*([A-HＡ-Ｈ])", an or "")
        if len(set(ms)) != 1:
            continue
        L = ms[0].replace("Ａ", "A")
        al = re.sub(r"[^A-Ha-h]", "", (a or ""))
        if len(al) != 1 or al.upper() == L:
            continue
        if MAT.search(st or "") or MAT.search(an or ""):
            continue
        ok, bad = judge(an or "")
        clean = L in ok and al.upper() in bad and (ok - {L}) == set() and L not in bad
        if clean:
            fix.append((qid, a, L))
        else:
            queue.append((qid, a, L))
    print("严格矛盾", len(fix) + len(queue), "可定向改写", len(fix), "待核", len(queue))
    for x in fix[:8]:
        print("  FIX", x)
    json.dump({"fix": fix, "queue": queue}, open(EXP + r"\故选不符台账_%s.json" % time.strftime("%Y%m%d_%H%M"), "w", encoding="utf-8"), ensure_ascii=False)
    if apply and fix:
        con.execute("create table if not exists _d421_fix_bak as select id, answer from questions where 0")
        con.executemany("insert into _d421_fix_bak values (?,?)", [(q, a) for q, a, L in fix])
        con.executemany("update questions set answer=? where id=?", [(L, q) for q, a, L in fix])
        # 待核清单打标，便于 /qc/review 看到
        con.execute("create table if not exists _d421_queue_bak as select id, txt_bad, txt_reason from questions where 0")
        con.executemany("insert into _d421_queue_bak values (?,?,?)",
                        [(q, con.execute("select txt_bad from questions where id=?", (q,)).fetchone()[0],
                          con.execute("select txt_reason from questions where id=?", (q,)).fetchone()[0]) for q, a, L in queue])
        con.executemany("update questions set txt_bad=1, txt_reason=? where id=?", [("故选与答案不符(待核)", q) for q, a, L in queue])
        con.commit()
        print("已改写答案", len(fix), " 已标记待核", len(queue))


if __name__ == "__main__":
    main()
