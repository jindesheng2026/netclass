# -*- coding: utf-8 -*-
"""D264 诊断：答案卷标记、配对失败卷的同目录候选、题号重复根因"""
import sys, os, re, sqlite3, json
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P, textkit

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
TMP = os.path.join(ROOT, 'data', 'media', '_d264tmp')
P.MEDIA_DIR = TMP

RIDS = [734845, 736336, 737554, 732928, 7458, 53658, 733195, 45523, 25278, 18128,
        732534, 735004, 16062, 56788, 732426, 56718, 27633, 6258, 6259, 6256]

con = sqlite3.connect(DB, timeout=120)
con.row_factory = sqlite3.Row

print('--- 20 卷基础信息 ---')
for rid in RIDS:
    r = con.execute('SELECT id,name,path,is_answer_key,parse_status,question_count,answer_count FROM resources WHERE id=?', (rid,)).fetchone()
    if not r:
        print(rid, '不存在'); continue
    print('%-6s ans_key=%s 题%-3s 答%-3s %-46s' % (rid, r['is_answer_key'], r['question_count'], r['answer_count'], (r['name'] or '')[:46]))

print('\n--- 18128 / 16062 同目录候选 ---')
for rid in (18128, 16062, 732426, 27633):
    r = con.execute('SELECT path,name FROM resources WHERE id=?', (rid,)).fetchone()
    d = os.path.dirname(r['path'])
    print('%-6s %s' % (rid, os.path.basename(r['path'])))
    try:
        fs = sorted(os.listdir(d))
    except Exception as e:
        print('   目录不可读', e); continue
    base = os.path.splitext(os.path.basename(r['path']))[0]
    for fn in fs:
        if fn.lower().endswith(('.pdf', '.docx')):
            import difflib
            s = difflib.SequenceMatcher(None, base, os.path.splitext(fn)[0]).ratio()
            if s >= 0.55:
                print('     %.2f  %s' % (s, fn[:70]))
    print('    共 %d 个文件' % len(fs))

print('\n--- 737554 / 732928 题号序列 ---')
for rid in (737554, 732928, 732534, 6258, 6259, 6256):
    r = con.execute('SELECT id,name,path,subject FROM resources WHERE id=?', (rid,)).fetchone()
    try:
        res = P.parse_resource(dict(r))
        qs = res[1]
    except Exception as e:
        print(rid, '解析失败', e); continue
    nos = []
    for q in qs:
        v = q.get('_num')
        if v is None:
            v = q.get('_paper_no')
        nos.append(v)
    print('%-6s 题%-3d 题号: %s' % (rid, len(qs), nos[:45]))
    dup = [n for n in set(nos) if nos.count(n) > 1]
    print('        重复: %s  缺失: %d' % (dup[:10], sum(1 for n in nos if n is None)))
