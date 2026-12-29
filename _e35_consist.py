# -*- coding: utf-8 -*-
"""D429：在池题的选项/答案状态一致性——五条选项截断、选项尾部渗解析、状态反转、残缺选项出池"""
import sqlite3, re, sys, json, os, time

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
SEEP = re.compile(r"【考点】|【分析】|【解答】|【点评】|【详解】|【点睛】|【专题】")


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(DB); con.execute("PRAGMA busy_timeout=900000")
    opt5, seep, ha, dump = [], [], [], []
    for qid, o, ans in con.execute("select id, options, answer from questions where pickable=1 and qtype='choice' and options like '[%'"):
        try:
            l = json.loads(o)
        except Exception:
            dump.append((qid, "options 不是 JSON 数组")); continue
        l = [str(x) for x in l]
        if any(not x.strip() for x in l) or len(l) < 3:
            dump.append((qid, "选项残缺(%d条/含空元素)" % len(l))); continue
        changed = False
        if len(l) > 4:
            opt5.append((qid, l[4][:60])); l = l[:4]; changed = True
        for i, v in enumerate(l):
            m = SEEP.search(v)
            if m and m.start() > 0:
                l[i] = v[:m.start()].strip().strip("。．,，；; ")
                seep.append((qid, i, v[m.start():m.start() + 30])); changed = True
        if changed:
            con.execute("update questions set options=? where id=?", (json.dumps(l, ensure_ascii=False), qid)) if apply else None
    print("五条→四条", len(opt5), "｜选项尾部渗解析截断", len(seep), "｜选项残缺出池", len(dump))
    if apply:
        con.commit()

    # 三选项题的合法性：答案必须是 A/B/C
    keep3, dum3 = 0, []
    for qid, o, ans in con.execute("select id, options, answer from questions where pickable=1 and qtype='choice' and options like '[%'"):
        try:
            l = json.loads(o)
        except Exception:
            continue
        if len(l) == 3:
            if (ans or "").strip()[:1] in ("A", "B", "C"):
                keep3 += 1
            else:
                dum3.append((qid, (ans or "")[:12]))
    print("三选项且答案在A-C(保留)", keep3, "｜三选项答案不是A-C(出池)", len(dum3))
    for x in dum3:
        dump.append((x[0], "三选项但答案=%s" % x[1]))

    # has_answer=1 但答案空
    ha = con.execute("select id from questions where pickable=1 and has_answer=1 and trim(coalesce(answer,''))=''").fetchall()
    print("有答案标记但答案空", len(ha))

    fp = os.path.join(EXP, "在池一致性_%s.json" % time.strftime("%Y%m%d_%H%M%S"))
    json.dump({"opt5": opt5, "seep": seep, "dump": dump, "ha": [x[0] for x in ha]}, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("台账", fp)

    if apply:
        con.execute("create table if not exists _d429_bak (id integer primary key, options text, has_answer int, pickable int)")
        ids = [x[0] for x in opt5] + [x[0] for x in seep] + [x[0] for x in dump] + [x[0] for x in ha]
        bak = []
        for qid in set(ids):
            r = con.execute("select options, has_answer, pickable from questions where id=?", (qid,)).fetchone()
            bak.append((qid,) + r)
        con.executemany("insert or replace into _d429_bak values (?,?,?,?)", bak)
        con.executemany("update questions set has_answer=0 where id=?", [(x[0],) for x in ha])
        con.executemany("update questions set pickable=0, txt_bad=1, txt_reason=? where id=?", [(r, i) for i, r in dump])
        con.commit()
        print("已出池", len(dump), "｜已改 has_answer", len(ha))


if __name__ == "__main__":
    main()
