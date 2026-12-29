# -*- coding: utf-8 -*-
"""答案字段剩余 7 张缺图：同样从源卷目录搬（补齐后答案侧也清零）"""
import os, json, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(ROOT, 'data', 'media')
J = json.load(open(os.path.join(ROOT, 'data', '_ana_imgchk2.json'), encoding='utf-8'))
miss = [m for m in J['miss'] if m['field'] == 'answer']
done = 0; fail = []
for m in miss:
    rid, fn = str(m['rid']), m['fn']
    src = fn[1:fn.find('_')] if fn.startswith('p') and '_' in fn else ''
    root = os.path.splitext(fn)[0]
    sd = os.path.join(MEDIA, src); dd = os.path.join(MEDIA, rid)
    got = []
    if os.path.isdir(sd):
        names = os.listdir(sd)
        if fn in names:
            got.append(fn)
        if root + '.png' in names:
            got.append(root + '.png')
    if not got:
        fail.append((rid, fn)); continue
    os.makedirs(dd, exist_ok=True)
    for g in got:
        p = os.path.join(sd, g); q = os.path.join(dd, g)
        if not os.path.exists(q):
            shutil.copy2(p, q)
    done += 1
print('搬入', done, '无源', len(fail), fail[:5])
