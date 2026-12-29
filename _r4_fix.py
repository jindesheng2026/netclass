# -*- coding: utf-8 -*-
"""指数（上标）丢失三题：#2144143 / #2259320 / #2139971"""
import sys, json
sys.path.insert(0, r"E:\jin\netclass")
import db

APPLY = "--apply" in sys.argv

FIX = {
    2144143: dict(
        options=["（﹣a）³＝a³", "（x﹣y）²＝x²﹣y²", "（a²）³＝a³", "（b+a）（b﹣a）＝b²﹣a²"],
        analysis=("根据有理数的乘方、完全平方公式、幂的乘方以及平方差公式逐项进行计算即可．\n"
                  "A．（﹣a）³＝﹣a³，因此选项 A 不符合题意；\n"
                  "B．（x﹣y）²＝x²﹣2xy+y²，因此选项 B 不符合题意；\n"
                  "C．（a²）³＝a⁶，因此选项 C 不符合题意；\n"
                  "D．（b+a）（b﹣a）＝b²﹣a²，因此选项 D 符合题意；\n"
                  "故选：D．\n"
                  "本题考查有理数的乘方、完全平方公式、幂的乘方以及平方差公式，掌握有理数的乘方的计算方法、"
                  "完全平方公式、平方差公式以及幂的乘方的计算法则是正确解答的前提。"),
    ),
    2259320: dict(
        options=["3x²y 与 3xy²", "-2x²y² 与 -2x", "-3ab² 与 4b²a", "3a² 与 3b²"],
        analysis=("本题考查同类项的定义，解题的关键是掌握同类项的定义：所含字母相同，并且相同字母的指数也相同的项叫做同类项，即可．\n"
                  "A、3x²y 与 3xy² 不是同类项；\n"
                  "B、-2x²y² 与 -2x 不是同类项，不符合题意；\n"
                  "C、-3ab² 与 4b²a 是同类项，符合题意；\n"
                  "D、3a² 与 3b² 不是同类项，不符合题意．\n"
                  "故选：C．"),
    ),
    2139971: dict(
        options=["a⁴·a³=a¹²", "(a³)²=a⁶", "a⁶÷a²=a³", "(-3x)²=-9x²"],
        analysis=("【知识点】积的乘方运算、同底数幂的除法运算、同底数幂相乘、幂的乘方运算\n"
                  "本题考查了同底数幂的除法，积的乘方、幂的乘方以及同底数幂的乘法；根据同底数幂的除法，积的乘方、"
                  "幂的乘方以及同底数幂的乘法进行计算即可求解。\n"
                  "解：A. a⁴·a³=a⁷，故该选项不正确，不符合题意；\n"
                  "B. (a³)²=a⁶，故该选项正确，符合题意；\n"
                  "C. a⁶÷a²=a⁴，故该选项不正确，不符合题意；\n"
                  "D. (-3x)²=9x²，故该选项不正确，不符合题意。\n"
                  "故选：B"),
    ),
}

for qid, f in FIX.items():
    old = db.q1("select options,analysis from questions where id=?", (qid,))
    print("\n" + "=" * 66)
    print("#%s" % qid)
    print("  修前 opts:", json.loads(old["options"] or "[]"))
    print("  修后 opts:", f["options"])
    print("  修前 ana:", (old["analysis"] or "").replace("\n", " ⏎ ")[:110])
    print("  修后 ana:", f["analysis"].replace("\n", " ⏎ ")[:110])

if APPLY:
    with db.db() as conn:
        conn.execute("PRAGMA busy_timeout=900000")
        conn.execute("drop table if exists _r4_bak")
        conn.execute("create table _r4_bak as select id,options,answer,analysis from questions where id in (2144143,2259320,2139971)")
        for qid, f in FIX.items():
            conn.execute("UPDATE questions SET options=?,analysis=? WHERE id=?",
                         (json.dumps(f["options"], ensure_ascii=False), f["analysis"], qid))
        conn.commit()
        print("\n已写库，备份 _r4_bak")
        for qid in FIX:
            r = conn.execute("select options,analysis from questions where id=?", (qid,)).fetchone()
            raw = (r[0] or "") + (r[1] or "")
            bad = sum(raw.count(c) for c in "0123456789") - 0
            # 检查：裸 ASCII 数字紧跟字母（指数未上标）形态
            import re
            hits = re.findall(r"[a-zA-Z])[0-9]+(?=[) 　=与]", raw) if False else []
            print("  #%s  裸指数残留: %s" % (qid, [m.group(0) for m in re.finditer(r"[a-zA-Z][0-9]+", raw)] or "无"))
else:
    print("\ndry（加 --apply 执行）")
