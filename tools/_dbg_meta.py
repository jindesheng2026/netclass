import os, sys, re
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db, textkit, parser
db.connect()
r = db.q1('select * from resources where id=?', (738717,))
lines, _ = textkit.extract_text_lines(r['path'], None, 'x', subsup=True)
txt = [x if isinstance(x, str) else str(x) for x in lines]
pat = re.compile(r'^[\s]*[（(]\s*20\d{2}\s*[·•・]')
hits = [l for l in txt if pat.match(l)]
print('raw hits', len(hits))
for h in hits[:3]: print(repr(h[:40]))
cl = parser.clean_lines(txt)
hits2 = [l for l in cl if pat.match(l)]
print('after clean', len(hits2))
for h in hits2[:3]: print(repr(h[:40]))
out = parser._meta_prefix_numbering(cl, '化学')
print('after func numbered', sum(1 for l in out if re.match(r'^\d+．[（(]', l)))
print('body num', sum(1 for l in cl[:int(len(cl)*0.6)] if parser.NUM_LINE.match(l)))
