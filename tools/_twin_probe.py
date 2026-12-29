# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); cur = con.cursor()
print("question_fp 行数:", cur.execute("select count(*) from question_fp").fetchone()[0])
print("不同 qid:", cur.execute("select count(distinct qid) from question_fp").fetchone()[0])
print("不同 fp:", cur.execute("select count(distinct fp) from question_fp").fetchone()[0])
print("一题多 fp 的题数:", cur.execute("select count(*) from (select qid from question_fp group by qid having count(*)>1)").fetchone()[0])
print("样本:", cur.execute("select * from question_fp limit 3").fetchall())
print("一 fp 多题的 fp 数:", cur.execute("select count(*) from (select fp from question_fp group by fp having count(*)>1)").fetchone()[0])
