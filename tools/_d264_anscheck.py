# -*- coding: utf-8 -*-
"""D264 补答案逐条核查：打印题干 + 补进去的答案，人工判脏"""
import sys, os, json, glob, sqlite3
sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
bak = sorted(glob.glob(os.path.join(ROOT, 'data', 'backup', 'D264_入库_*.json')))[-1]
b = json.load(open(bak, encoding='utf-8'))
con = sqlite3.connect(DB, timeout=120)
con.row_factory = sqlite3.Row
print('共 %d 条补答案' % len(b['answer_filled']))
for i, x in enumerate(b['answer_filled'], 1):
    q = con.execute('SELECT id,resource_id,qtype,stem,answer,options FROM questions WHERE id=?', (x['qid'],)).fetchone()
    print('\n[%d] qid%s rid%s %s' % (i, q['id'], q['resource_id'], q['qtype']))
    print('    题干 %s' % (q['stem'] or '')[:90].replace('\n', ' '))
    print('    补入 %r' % (q['answer'] or ''))
