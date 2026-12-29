# -*- coding: utf-8 -*-
import sys, sqlite3, fitz
DB = r'E:\jin\netclass\data\app.db'
rid = int(sys.argv[1])
c = sqlite3.connect(DB)
p = c.execute("select path,name from resources where id=?", (rid,)).fetchone()
c.close()
d = fitz.open(p[0])
print('== %s (%d 页) ==' % (p[1], d.page_count))
for i, pg in enumerate(d, 1):
    t = pg.get_text('text')
    print('\n----- p%d -----\n%s' % (i, t.strip()))
d.close()
