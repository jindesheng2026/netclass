# -*- coding: utf-8 -*-
"""调试 #1900569 为什么没切"""
import re
import sqlite3
import importlib.util

spec = importlib.util.spec_from_file_location('m', r'E:\jin\netclass\_f09_strip5.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
s = con.execute('select stem from questions where id=1900569').fetchone()['stem']
print(repr(s[-60:]))
ms = list(re.finditer(m.MARK, s))
print('markers', [(x.start(), x.group()) for x in ms])
x = ms[-1]
a, b = m.line_span(s, x.start(), x.end())
print('line span', a, b, 'len', b - a, 'is_title', m.is_title_span(s[a:b]))
for i in range(0, len(s), 40):
    pass
idx = s.rfind(' ', a, x.start())
print('last space before marker at', idx, repr(s[idx:idx+30]))
cand = s[idx + 1:x.end()]
print('cand', repr(cand), len(cand), bool(m.KW.search(cand)))
