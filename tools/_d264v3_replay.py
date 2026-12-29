# -*- coding: utf-8 -*-
"""v3 判据回放验证：
  1) 用 D264 那 14 条真实候选回放 dirty_answer，看能拦几条（目标：拦 10 条）
  2) 查 pre_add（本批已入库题数）为何没生效
"""
import sys, os, json, glob
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import importlib.util
spec = importlib.util.spec_from_file_location('tv3', r'E:\jin\netclass\tools\_d264_20vol.py')
tv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tv)

bak = sorted(glob.glob(r'E:\jin\netclass\data\backup\D264_入库_*.json'))
print('备份文件 %s' % bak)
b = json.load(open(bak[-1], encoding='utf-8'))
print('new 条数 %d；new[0] keys=%s' % (len(b['new']), list(b['new'][0].keys())))
pre = {}
for x in b['new']:
    pre[x['rid']] = pre.get(x['rid'], 0) + 1
print('pre_add=%s' % pre)

# 回放 14 条
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
print('\n--- 14 条候选回放 ---')
hit = 0
for x in b['answer_filled']:
    q = con.execute('SELECT stem,qtype FROM questions WHERE id=?', (x['qid'],)).fetchone()
    v = x['new']
    why = tv.dirty_answer(v, q['stem'], q['qtype'])
    print('%-8s %-6s %-22r → %s' % (x['qid'], q['qtype'], v[:20], why or '★漏过'))
    if why:
        hit += 1
print('\n拦住 %d / 14' % hit)
