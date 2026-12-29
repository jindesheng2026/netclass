# -*- coding: utf-8 -*-
"""把 reorder_lone_numbers 关掉跑一卷，看题数/质量回到基线没有"""
import sys, os
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import db, parser
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 9346
parser.reorder_lone_numbers = lambda lines, **k: lines
r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
res = parser.parse_resource(dict(r))
print('关掉重排后：题数', len(res[1]), '质量', res[3] if len(res) > 3 else None)
print('msg', res[2])
