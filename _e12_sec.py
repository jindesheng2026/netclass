# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db as _db
import parser

rid = int(sys.argv[1])
r = _db.q1('SELECT * FROM resources WHERE id=?', (rid,))
parser.MEDIA_DIR = os.path.join('data', '_dbg_media', str(rid))
os.makedirs(parser.MEDIA_DIR, exist_ok=True)
st, qs, msg, q = parser.parse_resource(r)
for i, x in enumerate(qs, 1):
    print('%2d sec=%-2s name=%-10s num=%-3s ans=%r' % (
        i, x.get('_sec'), (x.get('_sec_name') or '-'), x.get('_num'), (x.get('answer') or '')[:18]))
print('--- 行里的板块标题：')
lines = parser.textkit.lines_of(r) if hasattr(parser, 'textkit') else []
for ln in lines[:400]:
    if parser._sec_index(ln) or parser.is_section_header(ln)[0]:
        print('  [%s] %s' % (parser._sec_index(ln), ln[:60]))
