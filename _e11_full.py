# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db as _db
import parser
import ans_guard

rid = int(sys.argv[1])
lo, hi = int(sys.argv[2]), int(sys.argv[3])
r = _db.q1('SELECT * FROM resources WHERE id=?', (rid,))
parser.MEDIA_DIR = os.path.join('data', '_dbg_media', str(rid))
os.makedirs(parser.MEDIA_DIR, exist_ok=True)
st, qs, msg, q = parser.parse_resource(r)
for i, x in enumerate(qs, 1):
    if lo <= i <= hi:
        print('--- %d _num=%s [%s] 答案=%r' % (i, x.get('_num'), x.get('qtype'), x.get('answer')))
        print((x.get('stem') or '').replace('\n', ' / ')[:400])
        plain = ans_guard.IMG.sub(' ', x.get('stem') or '')
        print('    DRAW=%s BLANK=%s 判断=%s len=%d SOLVE=%s' % (
            bool(ans_guard.DRAW.search(x.get('stem') or '')),
            bool(ans_guard.BLANK.search(plain)), '判断' in (x.get('stem') or ''),
            len(plain), bool(ans_guard.SOLVEW.search(x.get('stem') or ''))))
        print('    判=%s' % ans_guard.judge(x))
