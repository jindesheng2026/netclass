# -*- coding: utf-8 -*-
u"""R01 命中卷的属性分布：rich 只对「数学 + PDF」生效，看覆盖多少"""
import sqlite3, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row
rows = c.execute("""SELECT DISTINCT q.resource_id rid, r.subject, r.ext, r.name
                    FROM questions q JOIN resources r ON r.id=q.resource_id
                    WHERE q.stem LIKE '%1 1 1%'""").fetchall()
print(u'R01 粗筛涉及 %d 卷' % len(rows))
cnt = collections.Counter((r['subject'], r['ext']) for r in rows)
for k, v in cnt.most_common(12):
    print(u'  %-8s %-6s %d 卷' % (k[0], k[1], v))
math_pdf = [r for r in rows if (r['subject'] or u'') == u'数学' and (r['ext'] or '').lower() == '.pdf']
print(u'\n数学 PDF 卷 %d 张（rich 可作用范围）' % len(math_pdf))
for r in math_pdf[:10]:
    print(u'  rid=%s %s' % (r['rid'], (r['name'] or '')[:56]))
