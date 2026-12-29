# -*- coding: utf-8 -*-
"""汇总：29 卷「人工看」的 184 处答案差异，按卷给出 写法差异 / 真差异 / 库对 / 盒对 / 抽不准
输出 data/export/答案错位核对小结_<ts>.md + .json
"""
import os, sys, json, glob, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

n = json.load(open(sorted(glob.glob(r'data/export/答案写法归一化_*.json'))[-1], encoding='utf-8'))
t = json.load(open(sorted(glob.glob(r'data/export/答案错位真值_*.json'))[-1], encoding='utf-8'))

still = {(i['rid'], i['seq']) for i in n['still_diff']}
tm = {}
names = {}
for v in t['vols']:
    names[v['rid']] = v['name']
    for i in v['items']:
        tm[(v['rid'], i['seq'])] = i

vols = {}
for v in json.load(open(sorted(glob.glob(r'data/export/replay_manualjudge_*.json'))[-1], encoding='utf-8'))['vols']:
    for x in v['diffs']:
        if x['cls'] != '都像答案但不同':
            continue
        vols.setdefault(v['id'], {'total': 0, 'fmt': 0, 'real': 0, 'lib': 0, 'box': 0, 'unk': 0})
        vols[v['id']]['total'] += 1
        k = (v['id'], x['src_seq'])
        if k not in still:
            vols[v['id']]['fmt'] += 1
            continue
        vols[v['id']]['real'] += 1
        i = tm.get(k, {})
        vd = i.get('verdict', '?')
        if vd == '库对':
            vols[v['id']]['lib'] += 1
        elif vd == '沙盒对':
            vols[v['id']]['box'] += 1
        else:
            vols[v['id']]['unk'] += 1

agg = {k: sum(v[k] for v in vols.values()) for k in ('total', 'fmt', 'real', 'lib', 'box', 'unk')}
ts = time.strftime('%Y%m%d_%H%M')
md = []
md.append('# 答案「错位」184 处核对小结（%s）\n' % ts)
md.append('口径：先把答案写法归一化（^n / 上标 / (a)/(b) 分数 / ∘ 角度 / 全半角 / 标点）再比；'
          '仍不同的是真差异，再去原卷取该题后面的内联【答案】判谁对。\n')
md.append('## 汇总\n')
md.append('- 差异总数 **%d**；其中**只是写法不同（内容相同）%d 处（%.0f%%）**，真差异 **%d 处**'
          % (agg['total'], agg['fmt'], 100.0 * agg['fmt'] / agg['total'], agg['real']))
md.append('- 真差异里：原卷内联答案**与库值一致 %d 处**、**与沙盒值一致 %d 处**、**两边都不一致（抽取串题/溢出，抽不准）%d 处**'
          % (agg['lib'], agg['box'], agg['unk']))
md.append('- 结论：错位是**双向**的，库和沙盒各自都可能吃到邻题的答案，**不能整类自动回写**；'
          '本轮 0 条自动写入（前面 D408 已写的 9 条是另一类：库坏→沙盒好）。\n')
md.append('## 逐卷\n')
md.append('| 卷id | 卷名 | 差异 | 仅写法 | 真差异 | 库对 | 盒对 | 抽不准 |')
md.append('|---|---|---|---|---|---|---|---|')
for rid, v in sorted(vols.items(), key=lambda kv: -kv[1]['total']):
    md.append('| %d | %s | %d | %d | %d | %d | %d | %d |' % (
        rid, (names.get(rid, '') or '')[:34], v['total'], v['fmt'], v['real'], v['lib'], v['box'], v['unk']))
md.append('')
md.append('## 判据（建议写入规则，待你确认）\n')
md.append('1. 报「答案不同」前**必须先归一化写法**，否则会把上标/分数/角度的排版差异当成错题 —— 这次 184 处里 %d 处只是写法。' % agg['fmt'])
md.append('2. 归一化后仍不同的，才允许去原卷取真值；真值必须**落在该题自身段落内**（到下一题题干为止），否则算抽不准，不动。')
md.append('3. 库与沙盒都命中原卷真值时按真值；只有一边命中且另一边不是写法差异时，才用真值替换（本轮真差异里这类 %d 处，先不批量写，等抽取按题号分区后再做）。' % (agg['lib'] + agg['box']))
md.append('4. 「抽不准」%d 处说明现在的取真值方式（题干定位 + 往后 200 行找【答案】）会串到下一题；'
          '根因是**题目与内联答案没有按题号分区**，修法在引擎层，不在逐条补。' % agg['unk'])
fp = os.path.join('data', 'export', '答案错位核对小结_%s.md' % ts)
open(fp, 'w', encoding='utf-8').write('\n'.join(md))
json.dump({'at': ts, 'agg': agg, 'vols': vols},
          open(os.path.join('data', 'export', '答案错位核对小结_%s.json' % ts), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('\n'.join(md[:12]))
print('→', fp)
