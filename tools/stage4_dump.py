# -*- coding: utf-8 -*-
r"""stage4_dump.py —— 打印某卷题目与解析开头对照"""
import sqlite3, re, sys

DB = r'E:\jin\netclass\data\app.db'
RE_HEAD = re.compile(r'^\s*(?:【[^】]{2,4}】)?\s*(\d{1,2})\s*[．.、]')
c = sqlite3.connect(DB)
rid = int(sys.argv[1])
for seq, qid, qt, stem, ans, ana in c.execute(
        "select seq, id, qtype, stem, answer, analysis from questions "
        "where resource_id=? and pickable=1 order by seq", (rid,)):
    m = RE_HEAD.match(ana or '')
    print('seq%-3d #%-8d %-6s 解析号=%-4s' % (seq, qid, qt, m.group(1) if m else '-'))
    print('   题: %s' % (stem or '')[:95].replace('\n', ' '))
    print('   答: %s' % (ans or '')[:40].replace('\n', ' '))
    print('   析: %s' % (ana or '')[:95].replace('\n', ' '))
c.close()
