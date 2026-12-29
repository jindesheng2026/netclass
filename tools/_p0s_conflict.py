# -*- coding: utf-8 -*-
u"""P0S 冲突抽查：库内答案 vs 新解析答案"""
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser
from series_repair import series_pairs, parse_ans_block, fingerprint, JUNK

rid = int(sys.argv[1]) if len(sys.argv) > 1 else 20133
conn = sqlite3.connect(r'data/app.db', timeout=90)
conn.row_factory = sqlite3.Row
r = conn.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
media = os.path.join(ROOT, 'data', 'media', str(rid))
os.makedirs(media, exist_ok=True)
lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
pairs = series_pairs(lines)
got = []
for (qa, qb, aa, ab) in pairs:
    qs = parser.parse_lines(lines[qa:qb], subject=(r['subject'] or ''), keep_num=True)
    if isinstance(qs, tuple):
        qs = qs[0]
    ans = parse_ans_block(lines[aa:ab])
    for q in qs:
        a = (ans.get(q.get('seq')) or u'').strip()
        if not a or (JUNK.search(a) and len(a) <= 6):
            continue
        fp = fingerprint(q.get('stem'))
        if len(fp) >= 12:
            got.append((fp, a, q.get('stem')))
rows = conn.execute('SELECT id,stem,answer FROM questions WHERE resource_id=?', (rid,)).fetchall()
idx = {}
for row in rows:
    idx.setdefault(fingerprint(row['stem']), []).append(row)
n = 0
for fp, a, st in got:
    c = idx.get(fp) or []
    if len(c) != 1:
        continue
    old = (c[0]['answer'] or u'').strip()
    if old and old != a and not JUNK.search(old):
        n += 1
        if n <= 30:
            print(u'#%s 库内=%r 新解=%r | %s' % (c[0]['id'], old[:30], a[:40], (st or u'')[:46]))
print(u'冲突共 %d 条' % n)
