# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import review_fixers
from issue_scan import DB

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
q = dict(c.execute('SELECT * FROM questions WHERE id=1919176').fetchone())
cand = review_fixers.build('R07', q)
print('note:', cand['note'])
print('safe:', cand['safe'])
print('--- stem ---'); print(cand['fields'].get('stem') or '(不改)')
print('--- options ---')
print(json.dumps(json.loads(cand['fields'].get('options') or '[]'), ensure_ascii=False, indent=1))
print('--- 原答案 ---'); print(q.get('answer'))
