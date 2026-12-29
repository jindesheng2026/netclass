# -*- coding: utf-8 -*-
import os, sys, re, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
s = con.execute("SELECT stem FROM questions WHERE id=13577").fetchone()[0]
def r(t):
    return re.sub(r'【IMG:[^】]+】', '〔图〕', t)

print('所有「解」位置:')
for m in re.finditer('解', s):
    print('  ', m.start(), '|', r(s[max(0, m.start() - 60):m.start() + 90]).replace('\n', ' '))

i63 = s.find('第63天')
print('\n第63天前 400 字:\n', r(s[max(0, i63 - 400):i63]).replace('\n', ' '))
con.close()
