# -*- coding: utf-8 -*-
"""解析字段修复前盘点：缺图引用去重、可捞源文件实存校验、断头段形态"""
import os, json, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(ROOT, 'data', 'media')
J = json.load(open(os.path.join(ROOT, 'data', '_ana_imgchk2.json'), encoding='utf-8'))

miss = [m for m in J['miss'] if m['field'] == 'analysis']
bad = [b for b in J['bad'] if b['field'] == 'analysis']
print('analysis 缺图引用:', len(miss), '断头段:', len(bad))

pairs = collections.Counter((str(m['rid']), m['fn']) for m in miss)
print('去重后 (卷,文件名) 组合:', len(pairs))

ext = collections.Counter(os.path.splitext(m['fn'])[1].lower() for m in miss)
print('扩展名分布:', dict(ext))

dir_cache = {}
def files_in(rid):
    if rid not in dir_cache:
        d = os.path.join(MEDIA, str(rid))
        dir_cache[rid] = set(os.listdir(d)) if os.path.isdir(d) else set()
    return dir_cache[rid]

def alt(fn, names):
    low = fn.lower()
    if low.endswith('.wmf') or low.endswith('.emf'):
        base = fn.rsplit('.', 1)[0]
        for e in ('.png', '.jpg', '.jpeg', '.gif'):
            if base + e in names:
                return True
    return False

ok = 0; nodir = 0; nosrc = 0; bysrc = []
for (rid, fn) in pairs:
    if not os.path.isdir(os.path.join(MEDIA, rid)):
        nodir += 1
    src = ''
    i = fn.find('p')
    # 文件名 p<卷号>_<n>
    if fn.startswith('p') and '_' in fn:
        src = fn[1:fn.find('_')]
    if src and src != rid:
        names = files_in(src)
        if fn in names or alt(fn, names):
            ok += 1
            bysrc.append(src)
            continue
    nosrc += 1
print('可搬:', ok, '无源:', nosrc, '目标卷目录不存在:', nodir)

print('断头段样本:')
for b in bad[:8]:
    print('  ', b['qid'], b['rid'], repr(b['seg']))
