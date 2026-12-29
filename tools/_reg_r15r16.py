# -*- coding: utf-8 -*-
u"""把 R15 / R16 登记进台账"""
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
rows = [
    ('R15', u'答案非法组合', u'单选题答案出现 AB/BB 这类双字母，多半是答案表错位',
     "SELECT id,resource_id,stem,answer,analysis FROM questions WHERE qtype='choice' "
     "AND has_answer=1 AND UPPER(TRIM(answer)) NOT IN ('A','B','C','D')",
     'py_always', u'非法组合出池待核 / 合法多选只标记',
     u"2026-12-11：非法组合 50 条出池（47 卷），合法多选 2806 条只打 issue_r15_multians 待核，未盲改 qtype"),
    ('R16', u'无答案题（解析里有结论）', u'has_answer=0 但解析末尾自带「故答案为 X」，可直接回补',
     "SELECT id,resource_id,stem,answer,analysis FROM questions WHERE has_answer=0 "
     "AND analysis LIKE '%故答案为%'",
     'py_always', u'取解析最后一处结论回补答案',
     u"2026-12-11：已回补 4395 条（fill 3887 / choice 508），判据要求结论后剩余正文 ≤80 字"),
]
for r in rows:
    c.execute("""INSERT INTO issue_registry(code,name,desc,judge_sql,py_filter,fix_policy,status)
                 VALUES(?,?,?,?,?,?,?)
                 ON CONFLICT(code) DO UPDATE SET name=excluded.name, desc=excluded.desc,
                 judge_sql=excluded.judge_sql, py_filter=excluded.py_filter,
                 fix_policy=excluded.fix_policy, status=excluded.status""", r)
c.commit()
print(u'登记完成：', [x[0] for x in rows])
