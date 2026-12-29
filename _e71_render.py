# -*- coding: utf-8 -*-
"""D437 step2: 看 #1736492 实际渲染出的 <img> 与墨迹指标"""
import os
import sys
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as web
import sqlite3

q = web.db.q1("select * from questions where id=1736492")
print('qtype', q['qtype'], 'rid', q['resource_id'])
with web.app.test_request_context('/'):
    html = web.render_q(q['stem'], q['resource_id'])
print('\n--- STEM HTML ---')
print(html)
print('\nink', web._img_ink(q['resource_id'], 'p735387_012.png'),
      'px', web._img_px(q['resource_id'], 'p735387_012.png'),
      'size', web._img_size(q['resource_id'], 'p735387_012.png'),
      'line_h', web._res_line_h(q['resource_id']),
      'kind', web._img_kind(q['resource_id'], 'p735387_012.png'),
      'hint', web._figure_hint(q['stem']))
