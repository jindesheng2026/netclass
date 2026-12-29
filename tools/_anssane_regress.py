# -*- coding: utf-8 -*-
"""parser._ans_sane 新门回归：
  1) D264 那 14 条真实候选回放（期望：拦 10 条脏值、放 4 条正确 A/B/C/D）
  2) 库里抽样 400 条已有答案，看新门误杀率（打印被拒样例供人判断）
"""
import sys, os, json, glob, sqlite3, random
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P

# 1) 历史候选回放
bak = sorted(glob.glob(r'E:\jin\netclass\data\backup\D264_入库_*.json'))[-1]
b = json.load(open(bak, encoding='utf-8'))
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
print('--- 14 条候选（期望拦 10 放 4）---')
hit = 0
for x in b['answer_filled']:
    q = con.execute('SELECT stem,qtype FROM questions WHERE id=?', (x['qid'],)).fetchone()
    qq = {'stem': q['stem'], 'qtype': q['qtype']}
    ok = P._ans_sane(qq, x['new'])
    print('%-8s %-6s %-20r → %s' % (x['qid'], q['qtype'], x['new'][:18], '★漏过' if ok else '拦住'))
    if not ok:
        hit += 1
print('拦住 %d / 14' % hit)

# 2) 抽样误杀
print('\n--- 库里抽样 400 条已有答案，看新门拒绝率 ---')
rows = [dict(r) for r in con.execute(
    "SELECT id,qtype,stem,answer FROM questions WHERE has_answer=1 AND length(answer)>0 "
    "AND answer NOT LIKE '%【IMG%' ORDER BY RANDOM() LIMIT 400")]
rej = []
for r in rows:
    if not P._ans_sane(r, r['answer']):
        rej.append(r)
print('拒绝 %d / %d = %.1f%%' % (len(rej), len(rows), 100 * len(rej) / max(1, len(rows))))
for r in rej[:14]:
    print('  %-8s %-6s ans=%-16r %s' % (r['id'], r['qtype'], r['answer'][:14], (r['stem'] or '')[:40].replace('\n', ' ')))
