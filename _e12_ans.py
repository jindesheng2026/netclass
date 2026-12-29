# -*- coding: utf-8 -*-
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db as _db
import parser

rid = int(sys.argv[1])
r = _db.q1('SELECT * FROM resources WHERE id=?', (rid,))
lines = parser.read_lines(r) if hasattr(parser, 'read_lines') else None
print('解析函数入口：', [n for n in dir(parser) if 'line' in n.lower()][:12])
