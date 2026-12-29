# -*- coding: utf-8 -*-
"""页图能不能出：先看八类病害的来源卷是什么格式，再看本机有没有 Word/LibreOffice 可转 PDF。"""
import os, sys, shutil, subprocess
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
import db

print('--- 八类命中题的来源卷格式 ---')
for r in db.qall("""SELECT code FROM issue_registry ORDER BY code"""):
    code = r['code']
    reg = db.q1('SELECT judge_sql FROM issue_registry WHERE code=?', (code,))['judge_sql']
    if not reg:
        continue
    cnt = reg.replace('SELECT id,resource_id,stem,answer,analysis FROM questions',
                      'SELECT COUNT(*) n FROM questions')
    try:
        n = db.q1(cnt)['n']
    except Exception as e:
        print(code, 'count fail', e); continue
    print(code, 'SQL 命中', n)

print('--- 全部在库题的来源卷扩展名（按卷数） ---')
rows = db.qall("""SELECT lower(r.ext) e, COUNT(DISTINCT r.id) papers, COUNT(q.id) qs
                  FROM questions q JOIN resources r ON r.id=q.resource_id GROUP BY e ORDER BY qs DESC""")
for r in rows:
    print(' ', r['e'], '卷', r['papers'], '题', r['qs'])

print('--- 转换能力 ---')
try:
    import win32com.client
    print(' win32com: 可用')
except Exception as e:
    print(' win32com: 不可用', e)
for p in (r'C:\Program Files\LibreOffice\program\soffice.exe',
          r'C:\Program Files (x86)\LibreOffice\program\soffice.exe'):
    print(' soffice', p, os.path.exists(p))
print(' soffice on PATH:', shutil.which('soffice'))

print('--- 样例卷 ---')
for rid in (44505, 32540, 30774, 37753):
    r = db.q1('SELECT id,name,path,ext FROM resources WHERE id=?', (rid,))
    print(rid, r['ext'], os.path.exists(r['path']), r['path'][:100])
