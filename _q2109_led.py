# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0, r"E:\jin\netclass")
import db
OUT = r"E:\jin\netclass\data\export\题干卷名与上标丢失_两题_20261214.csv"
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["题号", "卷名", "卷ID", "题序", "病因", "旧值", "新值"])
        # 2109740
        b = c.execute("select stem,answer,analysis from _q2109_bak where id=2109740").fetchone()
        bt = tuple(b)
        n = c.execute("select stem,answer,analysis from questions where id=2109740").fetchone()
        nt = tuple(n)
        rid, name = tuple(c.execute("select resource_id,name from questions q join resources r on r.id=q.resource_id where q.id=2109740").fetchone())
        w.writerow([2109740, name, rid, 21,
                    u"题干尾部混入卷名「2022-2023 学年广东省深圳市南山区七年级（下）期末数学试卷」",
                    bt[0][-60:].replace("\n", " ⏎ "), nt[0][-40:].replace("\n", " ⏎ ") + u"（卷名已删）"])
        w.writerow([2109740, name, rid, 21,
                    u"answer 字段整段是题干（376 字），不是答案；真答案散在解析里",
                    bt[1].replace("\n", " ⏎ ")[:100], nt[1].replace("\n", " ⏎ ")])
        w.writerow([2109740, name, rid, 21,
                    u"解析中部有重复断头（【解答】…「是等边」→「ACE 即可」→「）」）+ 尾部版权声明（邮箱/学号）",
                    u"1136 字（含重复段与声明）", u"929 字（已清理）"])
        # 2145111
        b2 = c.execute("select stem,analysis from _q2109_bak where id=2145111").fetchone()
        n2 = c.execute("select stem,analysis from questions where id=2145111").fetchone()
        rid2, name2 = tuple(c.execute("select resource_id,name from questions q join resources r on r.id=q.resource_id where q.id=2145111").fetchone())
        w.writerow([2145111, name2, rid2, 12,
                    u"上标全丢：2x ÷2y、2x−y、22、am÷an 都被拍平成裸字符",
                    tuple(b2)[0], tuple(n2)[0]])
        w.writerow([2145111, name2, rid2, 12,
                    u"解析同步补上标，并把【分析】【详解】【点睛】小节标回",
                    u"122 字", u"164 字"])
    print("台账 →", OUT)
