# -*- coding: utf-8 -*-
"""诊断一卷：解析结果 vs 原卷文本行（看切题边界错在哪）"""
import sys, os, json
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import db
import parser
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 44296
r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
print('卷', rid, r['name'], r['ext'])
res = parser.parse_resource(dict(r))
status, qs, msg, quality = res[0], res[1], res[2], res[3] if len(res) > 3 else None
print('status', status, 'msg', msg, 'quality', quality, '题数', len(qs))
for q in qs[:30]:
    print('--', q.get('_num'), q.get('qtype'), '| stem:', (q.get('stem') or '')[:60].replace('\n', ' / '),
          '| opts:', (q.get('options') or [])[:4])
if '--raw' in sys.argv:
    lines = parser._pdf_blocks(parser.__dict__.get('_x', '')) if False else None
