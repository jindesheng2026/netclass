import sqlite3, sys, re, os, collections
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
IMG = re.compile(r'【IMG:([^】]+)】')
print('--- 卷 31777：stem 内 IMG 数量分布 ---')
cnt = []
for r in c.execute('SELECT id,seq,qtype,stem,has_answer,pickable FROM questions WHERE resource_id=31777'):
    n = len(IMG.findall(r['stem'] or '')); cnt.append((r['seq'], r['id'], r['qtype'], n, len(r['stem'] or ''), r['has_answer'], r['pickable']))
print('排序前 12:', sorted(cnt, key=lambda x: -x[3])[:12])
print('分布:', sorted(collections.Counter(x[3] for x in cnt).items())[:12])
print('\n--- #13577 的图：张数与尺寸 ---')
q = c.execute('SELECT stem FROM questions WHERE id=13577').fetchone()
fs = IMG.findall(q['stem'])
print('图片引用 %d 张' % len(fs))
md = r'E:\jin\netclass\data\media\31777'
for f in fs[:14]:
    p = os.path.join(md, f)
    if os.path.exists(p):
        im = Image.open(p)
        print('  %-20s %4dx%-4d %.1fKB' % (f, im.width, im.height, os.path.getsize(p)/1024))
    else:
        print('  %-20s 缺失' % f)
print('\n--- #13578（seq2）图数 ---')
q2 = c.execute('SELECT stem FROM questions WHERE id=13578').fetchone()
f2 = IMG.findall(q2['stem'])
print('图片引用 %d 张' % len(f2))
for f in f2[:6]:
    p = os.path.join(md, f)
    if os.path.exists(p):
        im = Image.open(p); print('  %-20s %4dx%-4d' % (f, im.width, im.height))
