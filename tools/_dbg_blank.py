import os, sys, re
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db, textkit, parser
db.connect()
r = db.q1('select * from resources where id=?', (738674,))
lines, _ = textkit.extract_text_lines(r['path'], None, 'x', subsup=True)
txt = [x if isinstance(x, str) else str(x) for x in lines]
for i in (3,4,5,6):
    print(i, repr(txt[i][-30:]))
cl = parser.clean_lines(txt)
print('clean sample', repr(cl[3][-30:]))
pat = re.compile(r'[（(][\s　]{2,}[）)]\s*$')
print('hits raw', sum(1 for l in txt if pat.search(l)))
print('hits clean', sum(1 for l in cl if pat.search(l)))
print('tail chars', [hex(ord(c)) for c in txt[3][-12:]])
