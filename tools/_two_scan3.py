# -*- coding: utf-8 -*-
"""孤儿题 + 解析内嵌答案形态初筛"""
import os, re, sqlite3, collections
os.chdir(r"E:\jin\netclass")
conn = sqlite3.connect(r"data/app.db")
conn.row_factory = sqlite3.Row

n = conn.execute("SELECT COUNT(*) n FROM questions WHERE resource_id NOT IN (SELECT id FROM resources)").fetchone()["n"]
print("孤儿题（resource_id 不存在）", n)

tot = conn.execute("SELECT COUNT(*) n FROM questions").fetchone()["n"]
print("总题数", tot)

# 无答案但解析里带答案信号
pat = [
    ("【答案】", "%【答案】%"),
    ("答案：", "%答案：%"),
    ("故选", "%故选%"),
    ("故答案为", "%故答案为%"),
]
for label, like in pat:
    r = conn.execute("SELECT COUNT(*) n FROM questions WHERE has_answer=0 AND analysis LIKE ?", (like,)).fetchone()["n"]
    print("  无答案题 解析含「%s」: %d" % (label, r))

# 更贴合的形态：解析以答案开头（前 12 字内有「答案」「故选」「故答案为」）+ 解析很长
rows = conn.execute("""SELECT COUNT(*) n FROM questions
                       WHERE has_answer=0 AND analysis IS NOT NULL AND LENGTH(analysis)>=40
                         AND (substr(analysis,1,40) LIKE '%答案%' OR substr(analysis,1,40) LIKE '%故选%'
                              OR substr(analysis,1,40) LIKE '%故答案为%')""").fetchone()["n"]
print("候选（解析前 40 字含答案信号且解析≥40字）", rows)
