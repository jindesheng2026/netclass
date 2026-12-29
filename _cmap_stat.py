# -*- coding: utf-8 -*-
u"""乱码影响面：U+FFFD 与代理区字符占多少题/卷"""
import sqlite3, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id,q.resource_id,q.stem,r.subject,r.ext,r.name FROM questions q
 JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1""").fetchall()

def bad(s):
    for ch in (s or u''):
        o = ord(ch)
        if o == 0xFFFD or 0xD800 <= o <= 0xDFFF:
            return True
    return False

hit = [r for r in rows if bad(r['stem'])]
print('含乱码的在池题 %d，卷 %d' % (len(hit), len(set(r['resource_id'] for r in hit))))
print('  文件类型:', dict(collections.Counter((r['ext'] or '').lower().lstrip('.') for r in hit).most_common()))
print('  学科:', dict(collections.Counter(r['subject'] for r in hit).most_common(6)))
vols = collections.Counter(r['resource_id'] for r in hit)
print('  题数最多的卷:')
for rid, n in vols.most_common(10):
    nm = c.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()
    print('   卷%s %d 题 %s' % (rid, n, (nm['name'] if nm else '')[:44]))
