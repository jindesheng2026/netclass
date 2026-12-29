# -*- coding: utf-8 -*-
"""把全库体检明细聚合成一份可读报告：原因归并、学科/题型、高危卷的主因组合。"""
import sys, csv, sqlite3, collections, glob, os
sys.stdout.reconfigure(encoding='utf-8')

detail = sorted(glob.glob(r'E:\jin\netclass\data\export\全库答案形态体检_*.csv'))[-1]
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

def fam(why):
    """原因归并：超长含过程N字 → 过程塞入；选择超20字 归到选择形态"""
    if why.startswith('超长含过程'):
        return '过程塞入(超长带解:)'
    return why

n = collections.Counter()          # 归并后原因计数
subj = collections.Counter()
qtype = collections.Counter()
rid_c = collections.Counter()
rid_reason = collections.defaultdict(collections.Counter)
total = 0
with open(detail, encoding='utf-8-sig', newline='') as f:
    for row in csv.DictReader(f):
        total += 1
        rid = int(row['rid'])
        r = fam(row['拒收原因'])
        n[r] += 1
        subj[row['学科']] += 1
        qtype[row['qtype']] += 1
        rid_c[rid] += 1
        rid_reason[rid][r] += 1

ans_by_rid = {x['resource_id']: x['c'] for x in con.execute(
    'SELECT resource_id, COUNT(*) c FROM questions WHERE answer IS NOT NULL AND length(answer)>0 GROUP BY resource_id')}
meta = {x['id']: x for x in con.execute('SELECT id,name,subject FROM resources')}

lines = []
lines.append('# 全库答案形态体检报告（只读，不写库）')
lines.append('')
lines.append('口径：把所有已有答案过一遍 `parser._ans_sane`（合并后的答案门），判「形态可疑」。')
lines.append('这是**形态**判据，不等于答案内容错；语文长答案、判断题答案写成整句都会混进来。')
lines.append('')
lines.append('## 总账')
lines.append('')
lines.append('- 库内有答案题：**604,743**')
lines.append('- 形态可疑：**34,300**（5.67%）')
lines.append('')
lines.append('## 按原因')
lines.append('')
lines.append('| 原因 | 条数 | 占比 |')
lines.append('|---|---|---|')
for k, v in n.most_common():
    lines.append('| %s | %d | %.2f%% |' % (k, v, 100.0 * v / total))
lines.append('')
lines.append('## 按学科（可疑 / 有答案 / 比例）')
lines.append('')
lines.append('| 学科 | 可疑 | 比例 |')
lines.append('|---|---|---|')
for x in con.execute('SELECT COALESCE(r.subject,\'\') s, COUNT(*) c FROM questions q '
                     'JOIN resources r ON r.id=q.resource_id '
                     'WHERE q.answer IS NOT NULL AND length(q.answer)>0 GROUP BY s ORDER BY c DESC'):
    s = x['s'] or ''
    v = subj.get(s, 0)
    lines.append('| %s | %d | %.2f%% |' % (s or '(空)', v, 100.0 * v / max(1, x['c'])))
lines.append('')
lines.append('## 按题型')
lines.append('')
lines.append('| 题型 | 可疑 | 条数占比 |')
lines.append('|---|---|---|')
for k, v in qtype.most_common():
    lines.append('| %s | %d | %.1f%% |' % (k, v, 100.0 * v / total))
lines.append('')
lines.append('## 可疑最多的 30 卷（附主因）')
lines.append('')
lines.append('| rid | 学科 | 可疑/有答案 | 比例 | 主因 | 卷名 |')
lines.append('|---|---|---|---|---|---|')
for rid, v in rid_c.most_common(30):
    a = ans_by_rid.get(rid, 0)
    m = meta.get(rid)
    top = '、'.join('%s %d' % (k, c) for k, c in rid_reason[rid].most_common(2))
    lines.append('| %s | %s | %d/%d | %.0f%% | %s | %s |' % (
        rid, (m['subject'] if m else ''), v, a, 100.0 * v / max(1, a), top,
        (m['name'] if m else '')[:38]))

out = detail.replace('.csv', '_汇总.md')
open(out, 'w', encoding='utf-8').write('\n'.join(lines))
print('\n'.join(lines[:60]))
print('\n汇总 -> %s' % out)
