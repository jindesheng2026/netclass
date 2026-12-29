# -*- coding: utf-8 -*-
"""D441 事后体检：误伤检查"""
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

checks = {
    '∵后接小写拉丁/反斜杠': re.compile(u'∵[a-z\\\\{]'),
    '⊙ 误配': re.compile(u'⊙(?!O[A-Z\\u4e00-\\u9fff])'),
    '∴ 后紧跟字母': re.compile(u'∴[A-Za-z]'),
    '残留行首反斜杠': re.compile(u'(^|\\n)[ \\u3000]*\\\\[ \\u3000]*[A-Z]'),
    '残留 eO': re.compile(u'(?<![A-Za-z])e[ \\u3000]*[OABCNPQ](?=[ \\u3000]*[的为中上内相])'),
}
rows = cur.execute("select id,stem,analysis,options from questions where stem like '%∵%' or analysis like '%∵%' or analysis like '%⊙%' "
                   "or stem like '%⊙%' or stem like '%\\%' or analysis like '%\\%'").fetchall()
print('检查行', len(rows))
for name, pat in checks.items():
    n = 0
    ex = []
    for r in rows:
        for f in ('stem', 'analysis', 'options'):
            t = r[f] or ''
            ms = pat.findall(t)
            if ms:
                n += len(ms)
                if len(ex) < 5:
                    m = pat.search(t)
                    ex.append((r['id'], f, t[max(0, m.start() - 20):m.end() + 20].replace('\n', '⏎')))
    print('\n[%s] %d' % (name, n))
    for e in ex:
        print('   #%s [%s] %r' % e)
con.close()
