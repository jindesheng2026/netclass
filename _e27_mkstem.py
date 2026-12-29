# -*- coding: utf-8 -*-
"""D422 题干被解析/标答整段占用：切开，能救的救，救不了的标待补并出池
用法 python _e27_mkstem.py [--apply]
"""
import sqlite3, re, sys, json, time

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
MK = re.compile(r"【(?:标答|答案|解析|详解|点评|分析|考点|专题|解答|小题)】")
ANS_MK = re.compile(r"【(?:标答|答案)】")
AN_MK = re.compile(r"【(?:解析|详解|点评|分析|考点|专题|解答|小题)】")


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(DB)
    con.execute("PRAGMA busy_timeout=900000")
    rows = con.execute("select id,qtype,stem,coalesce(answer,''),coalesce(analysis,''),coalesce(has_answer,0),coalesce(pickable,1) from questions").fetchall()
    fix, dead = [], []
    for qid, t, st, a, an, ha, pk in rows:
        if not st:
            continue
        m = MK.search(st)
        if not m:
            continue
        head = st[:m.start()].strip()
        tail = st[m.start():]
        if len(head) < 8:
            dead.append((qid, st))
            continue
        newA = a
        newAn = an
        # 标答/答案 → 回填答案
        am = ANS_MK.search(tail)
        if am and not a.strip():
            cut = tail[am.end():]
            nxt = MK.search(cut)
            newA = (cut[:nxt.start()] if nxt else cut).strip()
            newA = re.sub(r"\s{2,}", " ", newA).strip(" ：:，,")
        # 解析类 → 回填解析（解析为空时）
        an2 = AN_MK.search(tail)
        if an2 and not an.strip():
            newAn = (tail[an2.start():]).strip()
        fix.append((qid, st, head, a, newA, an, newAn, ha, pk))
    print("题干含标记", len(fix) + len(dead), "｜可切开保留真题干", len(fix), "｜题干全被占(救不了)", len(dead))
    print("  可切开里 answer 空→回填", sum(1 for x in fix if not x[3].strip() and x[4]))
    print("  可切开里 analysis 空→回填", sum(1 for x in fix if not x[5].strip() and x[6]))
    # 一致性：新题干必须是旧题干前缀
    bad = [x for x in fix if not x[1].strip().startswith(x[2])]
    print("  新题干非旧题干前缀(异常)", len(bad), bad[:5])
    for x in fix[:6]:
        print("----", x[0], "ANS", repr(x[3][:25]), "->", repr(x[4][:25]))
        print("  STEM:", repr(x[2])[:120])
    for x in dead[:6]:
        print("DEAD", x[0], repr(x[1][:90]))
    json.dump({"fix": [x[:5] for x in fix], "dead": dead},
              open(EXP + r"\题干被解析占用_%s.json" % time.strftime("%Y%m%d_%H%M"), "w", encoding="utf-8"), ensure_ascii=False)
    if apply:
        if fix:
            con.execute("create table if not exists _d422_stem_bak as select id, stem, answer, analysis from questions where 0")
            con.executemany("insert into _d422_stem_bak values (?,?,?,?)", [(x[0], x[1], x[3], x[5]) for x in fix])
            con.executemany("update questions set stem=?, answer=?, analysis=?, has_answer=? where id=?",
                            [(x[2], x[4], x[6], 1 if x[4].strip() else x[7], x[0]) for x in fix])
        if dead:
            con.execute("create table if not exists _d422_dead_bak as select id, stem, pickable, txt_bad from questions where 0")
            con.executemany("insert into _d422_dead_bak values (?,?,?,?)",
                            [(q, s, con.execute("select pickable from questions where id=?", (q,)).fetchone()[0],
                              con.execute("select txt_bad from questions where id=?", (q,)).fetchone()[0]) for q, s in dead])
            con.executemany("update questions set txt_bad=1, txt_reason='题干整段是解析', pickable=0 where id=?", [(q,) for q, s in dead])
        con.commit()
        print("已切开", len(fix), " 已出池", len(dead))


if __name__ == "__main__":
    main()
