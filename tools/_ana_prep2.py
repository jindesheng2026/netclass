# -*- coding: utf-8 -*-
"""解析字段缺图引用：源文件可得性分类 + 体积估算"""
import os, json, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(ROOT, 'data', 'media')
J = json.load(open(os.path.join(ROOT, 'data', '_ana_imgchk2.json'), encoding='utf-8'))
miss = [m for m in J['miss'] if m['field'] == 'analysis']

pairs = sorted({(str(m['rid']), m['fn']) for m in miss})
dirs = {}
def files_of(rid):
    if rid not in dirs:
        d = os.path.join(MEDIA, rid)
        dirs[rid] = set(os.listdir(d)) if os.path.isdir(d) else set()
    return dirs[rid]

cls = collections.Counter()
size = collections.Counter()
need_conv = []
examples = collections.defaultdict(list)

for rid, fn in pairs:
    ext = os.path.splitext(fn)[1].lower()
    src = fn[1:fn.find('_')] if fn.startswith('p') and '_' in fn else ''
    names = files_of(src) if src else set()
    root = os.path.splitext(fn)[0]
    twin = root + '.png' in names
    direct = fn in names
    if ext in ('.png', '.jpg', '.jpeg', '.gif'):
        if direct:
            cls['源盘有原图，直接拷'] += 1
            p = os.path.join(MEDIA, src, fn)
            size['直接拷'] += os.path.getsize(p)
        else:
            cls['无源（原图不在）'] += 1
    else:  # wmf/emf
        if twin:
            cls['源盘有 png 替身，拷 png'] += 1
            p = os.path.join(MEDIA, src, root + '.png')
            size['拷png'] += os.path.getsize(p)
        elif direct:
            cls['源盘只有 wmf，要渲染'] += 1
            need_conv.append((rid, src, fn))
            size['要渲染'] += os.path.getsize(os.path.join(MEDIA, src, fn))
        else:
            cls['无源（wmf 也没有）'] += 1

for k, v in cls.items():
    print('%-22s %6d  %8.1f MB' % (k, v, size.get(('直接拷' if '直接' in k else '拷png' if 'png' in k else '要渲染'), 0) / 1048576.0 if True else 0))
print('合计组合', len(pairs), '需要渲染的 wmf', len(need_conv))
print('渲染样本:', need_conv[:5])
