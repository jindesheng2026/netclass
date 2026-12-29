# -*- coding: utf-8 -*-
"""D436 卷名归属核查：S3b 命中题按卷看卷名，确认「易错题/知识梳理」系列"""
import re
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
ERR = re.compile(r'漏解|错解|算错|出错|错位|无效|舍去|删除|漏掉|防止|避免|切忌|切记|杜绝|默认|忽略|不取舍|直接保留')
STOP = ('请', '求', '解', '计', '证', '画', '判', '选', '填', '写', '说', '把', '用', '如', '已', '若', '下')

con = sqlite3.connect(DB)
con.execute('PRAGMA busy_timeout=900000')
rows = con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,r.name
                      FROM questions q JOIN resources r ON r.id=q.resource_id
                      WHERE q.pickable=1""").fetchall()
import collections
byres = collections.defaultdict(list)
for id_, rid, qt, st, nm in rows:
    s = st or ''
    flat = re.sub(r'\s+', '', s)
    if (len(flat) <= 80 and '_' not in s and '＿' not in s and '？' not in flat and '?' not in flat
            and flat.endswith('。') and flat[0] not in STOP and ERR.search(flat) and '（' not in flat[:4]):
        byres[(rid, nm)].append(id_)
for (rid, nm), ids in sorted(byres.items(), key=lambda kv: -len(kv[1])):
    print('rid=%-7d 命中 %-2d | %s' % (rid, len(ids), nm[:70]))
