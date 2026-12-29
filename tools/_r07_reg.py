# -*- coding: utf-8 -*-
"""只更新 R07 一行台账判据（避免 --init 把别的类的 last_count 清空），然后扫 R07。"""
import os, sys, sqlite3
os.chdir(r'E:\jin\netclass')
sys.path.insert(0, r'E:\jin\netclass\tools')
import issue_scan as IS

SQL = ("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE "
       "(stem LIKE '%（）' OR stem LIKE '%()' OR stem LIKE '%（　）') "
       "AND (options IS NULL OR options='' OR options='[]')")
c = sqlite3.connect(IS.DB)
c.execute("""UPDATE issue_registry SET name=?, desc=?, judge_sql=?, py_filter=?, fix_policy=?, status=?
             WHERE code='R07'""",
          ('选择题丢选项（尾部括号）',
           '题干以「（）」收尾、库里没有选项，答案却是 A/B/C/D —— 选项在原卷里是图，解析器没抓到',
           SQL, 'py_r07_tail',
           '题干里串着 A–D 的切出来复位成 options；切不出的先出池，等整卷重解析',
           '判据 2026-12-11 建，30 题 / 21 在池'))
c.commit()

rows = c.execute(SQL).fetchall()
C = sqlite3.connect(IS.DB)
C.row_factory = sqlite3.Row
rows = C.execute(SQL).fetchall()
hit = [x for x in rows if IS.py_r07_tail(x['stem'], x['answer'], x['analysis'])]
print('粗筛', len(rows), '命中', len(hit), '卷', len({x['resource_id'] for x in hit}))
for x in hit[:6]:
    print('  #%d rid=%d %s' % (x['id'], x['resource_id'], (x['stem'] or '')[-60:].replace('\n', ' ')))
C.execute('UPDATE issue_registry SET last_count=?, last_scan_at=? WHERE code=?',
          (len(hit), '2026-12-11 01:40', 'R07'))
C.commit()
print('R07 台账已写', len(hit))
