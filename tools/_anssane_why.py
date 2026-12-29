# -*- coding: utf-8 -*-
"""parser._ans_sane 返回原因版回归：14 条历史候选 + 库里抽样 400 条的拒绝原因分布"""
import sys, os, json, glob, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P

bak = sorted(glob.glob(r'E:\jin\netclass\data\backup\D264_入库_*.json'))[-1]
b = json.load(open(bak, encoding='utf-8'))
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

print('--- 14 条历史候选（期望拦 10 放 4）---')
hit = 0
for x in b['answer_filled']:
    q = con.execute('SELECT stem,qtype FROM questions WHERE id=?', (x['qid'],)).fetchone()
    ok, why = P._ans_sane({'stem': q['stem'], 'qtype': q['qtype']}, x['new'], why=True)
    print('%-8s %-6s %-22r → %s' % (x['qid'], q['qtype'], x['new'][:20], ('放行' if ok else '拦住[' + why + ']')))
    if not ok:
        hit += 1
print('拦住 %d / 14' % hit)

print('\n--- 库里固定 400 条已有答案（ORDER BY id 定段，保证多轮可比）---')
rows = [dict(r) for r in con.execute(
    "SELECT id,qtype,stem,answer FROM questions WHERE has_answer=1 AND length(answer)>0 "
    "AND answer NOT LIKE '%【IMG%' AND id%263=0 ORDER BY id LIMIT 400")]
rej, reasons = [], {}
for r in rows:
    ok, why = P._ans_sane(r, r['answer'], why=True)
    if not ok:
        rej.append((r, why))
        reasons[why] = reasons.get(why, 0) + 1
print('拒绝 %d / %d = %.1f%%' % (len(rej), len(rows), 100 * len(rej) / max(1, len(rows))))
print('原因分布：')
for k, n in sorted(reasons.items(), key=lambda t: -t[1]):
    print('  %-14s %d' % (k, n))
print('\n按原因抽样（每类最多 3 条）：')
shown = {}
for r, why in rej:
    if shown.get(why, 0) >= 3:
        continue
    shown[why] = shown.get(why, 0) + 1
    print('  [%s] %-8s %-6s ans=%r' % (why, r['id'], r['qtype'], r['answer'][:40]))
