# -*- coding: utf-8 -*-
"""695 卷 failed：同目录有没有「带答案」的兄弟文件（解析版/教师版/含答案），是否已入库。
用于判断「先重试」还是「先补答案源」。只读。"""
import csv
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import db

ANS_RE = re.compile(r'(解析版|教师版|含答案|答案解析|参考答案|答案版|详解版)')
NOANS_RE = re.compile(r'(学生版|原卷版|原卷|空白版)')

rows = db.qall("SELECT id,name,path,ext FROM resources WHERE parse_status='failed' ORDER BY id")
lib = {r['path']: r for r in db.qall("SELECT path,id,answer_count,parse_status FROM resources")}
out = []
n_has = n_inlib_ok = 0
for r in rows:
    p = r['path'] or ''
    d, fn = os.path.dirname(p), os.path.basename(p)
    if not d or not os.path.isdir(d):
        out.append({'rid': r['id'], 'name': (r['name'] or '')[:40], 'sib': '', 'inlib': '', 'ans': '', 'status': ''})
        continue
    stem = os.path.splitext(fn)[0]
    try:
        files = os.listdir(d)
    except Exception:
        files = []
    cands = []
    for f in files:
        if f == fn:
            continue
        if os.path.splitext(f)[1].lower() not in ('.doc', '.docx', '.pdf'):
            continue
        fstem = os.path.splitext(f)[0]
        # 同主题：去掉「学生版/原卷版/解析版/教师版」等修饰后主干相同
        a = NOANS_RE.sub('', stem)
        b = ANS_RE.sub('', fstem)
        a = re.sub(r'[（(）)\s\-—_]+', '', a)
        b = re.sub(r'[（(）)\s\-—_]+', '', b)
        if ANS_RE.search(f) and (a == b or (len(a) > 8 and a[:14] == b[:14])):
            cands.append(f)
    sib = cands[0] if cands else ''
    inlib = ''
    ans = ''
    status = ''
    if sib:
        n_has += 1
        sp = os.path.join(d, sib)
        row = lib.get(sp)
        if row:
            inlib = 'Y'
            ans = row['answer_count']
            status = row['parse_status']
            if row['answer_count'] and row['answer_count'] >= 1:
                n_inlib_ok += 1
        else:
            inlib = 'N'
    out.append({'rid': r['id'], 'name': (r['name'] or '')[:40], 'sib': sib[:44],
                'inlib': inlib, 'ans': ans, 'status': status})

path = os.path.join(ROOT, 'data', 'export', 'failed_sibling.csv')
with open(path, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['rid', 'name', 'sib', 'inlib', 'ans', 'status'])
    w.writeheader()
    w.writerows(out)

print('695 卷中同目录存在带答案兄弟文件：%d' % n_has)
print('  其中兄弟已入库且有答案：%d' % n_inlib_ok)
from collections import Counter
print('  兄弟入库状态：', dict(Counter(x['inlib'] for x in out if x['sib'])))
print('  兄弟在库但无答案/未解析：', dict(Counter(x['status'] for x in out if x['sib'] and x['inlib'] == 'Y')))
print('\n样例：')
for x in [y for y in out if y['sib']][:15]:
    print('  %6d %-40s -> %-40s 在库%s 答案%s' % (x['rid'], x['name'], x['sib'], x['inlib'] or '-', x['ans'] or '-'))
print('\n明细 -> %s' % path)
