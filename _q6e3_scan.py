# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    print("=== A 行列式拍平（规定符号 + stem 含散落字母行） ===")
    n1 = c.execute("select count(*) from questions where pickable=1 and stem like '%规定符号%'").fetchone()[0]
    n2 = c.execute("select count(*) from questions where pickable=1 and stem like '%规定符号%' and stem not like '%【IMG:%'").fetchone()[0]
    print("  规定符号 共", n1, "| 无 IMG 的", n2)
    print()
    print("=== B 题干过短 + analysis 尾含题干特征 ===")
    n = c.execute("""select count(*) from questions where pickable=1 and length(stem)<60
      and (analysis like '%阅读以上%' or analysis like '%阅读下列%' or analysis like '%解答下列问题%'
        or analysis like '%（第一步）%' or analysis like '%【问题提出】%' or analysis like '%【探究】%')""").fetchone()[0]
    print("  候选", n)
    print()
    print("=== C 分式竖排拍平（stem 里数字/变量分居多行） ===")
    n = c.execute("""select count(*) from questions where pickable=1 and qtype in ('fill','choice')
      and stem like '%\n%' and length(stem)<40""").fetchone()[0]
    print("  短多行题干 候选", n)
    print()
    print("=== D 选项里塞【答案】图 ===")
    n = c.execute("select count(*) from questions where pickable=1 and options like '%【答案】%'").fetchone()[0]
    print("  选项含「【答案】」", n)
    n2 = c.execute("""select count(*) from questions where pickable=1 and options like '%【IMG:%'
      and (options like '%【分析】%' or options like '%【详解】%' or options like '%【答案】%' or options like '%故选%')""").fetchone()[0]
    print("  选项含 IMG 且含解析标记", n2)
    print()
    print("=== E 绝对值竖线变 ? ===")
    n = c.execute("select count(*) from questions where pickable=1 and stem like '%?，%' and stem like '%?%'").fetchone()[0]
    print("  「?，」候选", n)
    n2 = c.execute("select count(*) from questions where pickable=1 and (stem like '%|m|%' or stem like '%|n|%')").fetchone()[0]
    print("  含 |m|/|n| 的", n2)
    print()
    print("=== F 答案带 ## 双份 ===")
    n = c.execute("select count(*) from questions where pickable=1 and answer like '%##%'").fetchone()[0]
    print("  answer 含 ##", n)
    print()
    print("=== G stem 以「则x=」等无横线结尾 ===")
    n = c.execute("""select count(*) from questions where pickable=1 and qtype='fill'
      and (stem like '%则x=%' or stem like '%则x＝%' or stem like '%，则%=' or stem like '%＝%') 
      and stem not like '%___%' and stem not like '%__%'""").fetchone()[0]
    print("  fill 无下划线", n)
