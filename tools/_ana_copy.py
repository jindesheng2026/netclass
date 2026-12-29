# -*- coding: utf-8 -*-
"""解析字段第 2 步：把缺的图从「文件名卷号」目录搬进本卷目录
判定：原文件名在源卷目录有就拷它；wmf/emf 另拷同名 png（浏览器只认 png）；
      只有 png 替身就拷 png。目标卷目录不存在就建。已存在的不覆盖。
输出：data\export\解析图搬入_清单.csv、data\_ana_copy.txt
"""
import os, json, csv, collections, shutil
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(ROOT, 'data', 'media')
J = json.load(open(os.path.join(ROOT, 'data', '_ana_imgchk2.json'), encoding='utf-8'))
miss = [m for m in J['miss'] if m['field'] == 'analysis']
pairs = sorted({(str(m['rid']), m['fn']) for m in miss})
print('待搬组合', len(pairs))

dirs = {}
def files_of(rid):
    if rid not in dirs:
        d = os.path.join(MEDIA, rid)
        dirs[rid] = set(os.listdir(d)) if os.path.isdir(d) else set()
    return dirs[rid]

st = collections.Counter()
manifest = []

def one(rid, fn):
    ext = os.path.splitext(fn)[1].lower()
    src = fn[1:fn.find('_')] if fn.startswith('p') and '_' in fn else ''
    root = os.path.splitext(fn)[0]
    dst_dir = os.path.join(MEDIA, rid)
    src_dir = os.path.join(MEDIA, src) if src else ''
    got = []
    if src and src != rid and os.path.isdir(src_dir):
        names = files_of(src)
        if fn in names:
            got.append(fn)
        if ext in ('.wmf', '.emf') and root + '.png' in names:
            got.append(root + '.png')
        if not got and root + '.png' in names:
            got.append(root + '.png')
    if not got:
        return ('无源', rid, fn, '')
    kind = '已存在' if all(g in files_of(rid) for g in got) else '搬入'
    if kind == '搬入':
        os.makedirs(dst_dir, exist_ok=True)
        for g in got:
            srcp = os.path.join(src_dir, g)
            dstp = os.path.join(dst_dir, g)
            if not os.path.exists(dstp):
                try:
                    shutil.copy2(srcp, dstp)
                except Exception as e:
                    return ('拷贝失败:%s' % e, rid, fn, src)
    return (kind, rid, fn, src)

with ThreadPoolExecutor(max_workers=8) as ex:
    for r in ex.map(lambda a: one(*a), pairs):
        st[r[0]] += 1
        if r[0] != '已存在':
            manifest.append(r)

print(dict(st))
with open(os.path.join(ROOT, 'data', 'export', '解析图搬入_清单.csv'), 'w',
          encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['结果', '试卷rid', '文件名', '来源卷'])
    w.writerows(manifest)
print('清单行数', len(manifest))
