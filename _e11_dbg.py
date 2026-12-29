# -*- coding: utf-8 -*-
"""看守卫到底清了哪几题：打印每题 编号/题型/题干尾/答案/判词"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db as _db
import parser
import ans_guard

rid = int(sys.argv[1])
r = _db.q1('SELECT * FROM resources WHERE id=?', (rid,))
parser.MEDIA_DIR = os.path.join('data', '_dbg_media', str(rid))
os.makedirs(parser.MEDIA_DIR, exist_ok=True)
status, qs, msg, qual = parser.parse_resource(r)
print('卷%d %s：%d 题 %s' % (rid, r['name'][:50], len(qs), msg[:60]))
for i, q in enumerate(qs, 1):
    a = (q.get('answer') or '').strip()
    why = ans_guard.judge(q)
    tail = ans_guard._tail(q.get('stem'))
    print('%2d _num=%-4s [%-6s] 尾=%s 答案=%s %s' % (
        i, q.get('_num'), q.get('qtype'), tail[-8:], repr(a)[:26],
        ('← 清空：' + why) if why else ''))
