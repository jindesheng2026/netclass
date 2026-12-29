# -*- coding: utf-8 -*-
"""谁给 43133 第 13 题塞了 ×：逐个 merge 函数前后比对"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db as _db
import parser

rid = int(sys.argv[1])
r = _db.q1('SELECT * FROM resources WHERE id=?', (rid,))

NAMES = [n for n in dir(parser) if n.startswith('_merge')]
orig = {}
for n in NAMES:
    f = getattr(parser, n)
    orig[n] = f

    def make(name, fn):
        def w(*a, **k):
            qs = a[0]
            before = [(q.get('_num'), q.get('answer')) for q in qs]
            out = fn(*a, **k)
            after = [(q.get('_num'), q.get('answer')) for q in qs]
            for b, c in zip(before, after):
                if b[1] != c[1]:
                    print('  [%s] _num=%s %r -> %r' % (name, b[0], b[1], c[1]))
            return out
        return w
    setattr(parser, n, make(n, f))

parser.MEDIA_DIR = os.path.join('data', '_dbg_media', str(rid))
os.makedirs(parser.MEDIA_DIR, exist_ok=True)
print('解析卷 %d' % rid)
st, qs, msg, q = parser.parse_resource(r)
print('结果：')
for i, x in enumerate(qs, 1):
    if x.get('answer'):
        print('  %2d sec=%s %s _num=%s ans=%r' % (i, x.get('_sec'), x.get('_sec_name'), x.get('_num'), x.get('answer')[:20]))
