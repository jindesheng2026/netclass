# -*- coding: utf-8 -*-
"""D436 S3b 试算：短句 + 无题目指令 + 错因词（只读，看量与误伤）"""
import re
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
ERR = re.compile(r'漏解|错解|算错|出错|错位|无效|舍去|删除|漏掉|防止|避免|切忌|切记|杜绝|默认|忽略|不取舍|直接保留')
STOP = ('请', '求', '解', '计', '证', '画', '判', '选', '填', '写', '说', '把', '用', '如', '已', '若', '下')

con = sqlite3.connect(DB)
con.execute('PRAGMA busy_timeout=900000')
rows = con.execute("SELECT id,resource_id,qtype,stem FROM questions WHERE pickable=1").fetchall()
hit = []
for id_, rid, qt, st in rows:
    s = st or ''
    flat = re.sub(r'\s+', '', s)
    if (len(flat) <= 80 and '_' not in s and '＿' not in s and '？' not in flat and '?' not in flat
            and flat.endswith('。') and flat[0] not in STOP and ERR.search(flat) and '（' not in flat[:4]):
        hit.append((id_, rid, qt, flat))
print('命中 %d' % len(hit))
for x in hit:
    print('  #%-8d rid=%-6d %-5s | %s' % (x[0], x[1], x[2], x[3][:90]))
