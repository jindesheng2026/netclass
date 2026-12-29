# -*- coding: utf-8 -*-
"""更新 R07 台账的处置口径文案（判据不变，只改 fix_policy 与 status）。"""
import os, sys, sqlite3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DBP = os.path.join(ROOT, 'data', 'app.db')
c = sqlite3.connect(DBP, timeout=60)
POLICY = ('先看原卷文本层：A–D 有字（解析器漏抓）→ 自动补回 options，题留着；'
          'A–D 是图或公式图 → 才考虑出池（出池前须人工看原卷）；'
          '题干吞了上一题的 B/C/D 选项、或判断题被当选择题 → 不自动改，转手工/整卷重解析')
ST = '25 题：5 可自动补选项 / 18 需人工看原卷（多为图选项）/ 2 手工'
c.execute('UPDATE issue_registry SET fix_policy=?, status=? WHERE code=?', (POLICY, ST, 'R07'))
c.commit()
for r in c.execute('SELECT code,name,last_count,fix_policy,status FROM issue_registry WHERE code=?', ('R07',)):
    print(dict(zip(['code', 'name', 'last_count', 'fix_policy', 'status'], r)))
