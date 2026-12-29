# -*- coding: utf-8 -*-
"""七下解析报告（可打印 Markdown）+ 交付 CSV"""
import csv, glob, os, shutil, collections, statistics

f = sorted(glob.glob(r'data\export\D7B_七下数学_*.csv'))[-1]
df = f.replace('D7B_七下数学_', 'D7B_差异明细_')
rows = list(csv.DictReader(open(f, encoding='utf-8-sig'))
            ) if False else list(csv.DictReader(open(f, encoding='utf-8-sig')))
ts = os.path.basename(f).replace('D7B_七下数学_', '').replace('.csv', '')

sw = [r for r in rows if '期中' in r['name'] or '月考' in r['name']]
zx = [r for r in rows if r not in sw and r['kind'] == 'paper']
non = [r for r in rows if r['kind'] != 'paper' or r['why'].startswith('整本教辅')]

ok = [r for r in sw if r['verdict'] == '可入库']
wait = [r for r in sw if r['verdict'] == '需确认']
no = [r for r in sw if r['verdict'] == '不入库']

nq = sum(int(r['nq']) for r in ok)
na = sum(int(r['nans']) for r in ok)

L = []
L.append('# 七下数学试卷解析报告\n')
L.append('目录：`D:\\资料库\\04 待归类\\新增初中数学试卷\\七下数学`　共 45 份　生成时间 %s\n' % ts)
L.append('## 一、结论\n')
L.append('- 45 份分成：**标准套卷 26 / 专项题集 15 / 整本教辅 3 / 无法解析 1**（扫描版知识点汇总）。')
L.append('- 26 份套卷里 **15 份可入库**（合计 %d 题、%d 带答案，答案覆盖 %.0f%%）、11 份需确认、0 份直接弃用。' % (nq, na, na / max(1, nq) * 100))
L.append('- **库内 26 份同名卷全部是「同名异卷」**：逐题比对题干相似度中位数 0.08–0.26、同题数 0，即名字一样、内容完全不同的另一份卷。所以这 15 卷按「新增卷」入库（名字加「（新增·七下）」），不覆盖旧卷。')
L.append('- 15 份专项题集全部不进库：页均 0.2–0.5 题/页，题量不足以成卷。\n')
L.append('## 二、26 份套卷逐卷判定\n')
L.append('| 卷名 | 页 | 题 | 答案 | 对照率 | 库内同名题数 | 判定 |')
L.append('|---|---|---|---|---|---|---|')
for r in sorted(sw, key=lambda x: (x['verdict'] != '可入库', x['name'])):
    nb = int(r['nbank'] or 0)
    L.append('| %s | %s | %s | %s | %s | %s | %s |' % (
        r['name'], r['npages'], r['nq'], r['nans'], r['cov'],
        nb if nb > 0 else '无同名', r['why'][:34]))

L.append('\n## 三、需确认 11 卷的原因\n')
L.append('| 原因 | 卷数 | 卷 |')
L.append('|---|---|---|')
byk = collections.defaultdict(list)
for r in wait:
    k = r['why'].split('(')[0].split('：')[0]
    byk[k].append(r['name'])
for k, v in byk.items():
    L.append('| %s | %d | %s |' % (k, len(v), '、'.join(x.replace('7下数学', '') for x in v)))

L.append('\n## 四、解析修了两处口径（本批落地，已写入规则 §66n）\n')
L.append('1. **原卷+解析版合体**：这类 PDF 前半是空白题目卷，文末是完整答案解析。旧逻辑逐条按题干相似度合并（阈值 0.80、长度≥8 字），漏掉短题干和符号重排过的题，导致题号重复。改为：先按「题号二次出现 + 后半答案密集 + 题干中位相似≥0.55」定位答案段，整段按题号对齐（同号只吸答案、绝不新增同号题、原卷缺号才补题），再按题号归位、最后逐条合并残余。26 卷里 23 卷题号恢复为严格 1..N。')
L.append('2. **页均判据**：旧口径「页数≥20 且题/页<1.0」会把正常套卷（24 题 25 页）也判成解析不足。改为 **题/页<0.6**，只抓真正的「页多题少」专项题集。')
L.append('3. 新增硬闸：**答案覆盖<80% 不入库**（对应老师「先确认有答案才入库」口径）。')

L.append('\n## 五、专项题集与整本教辅\n')
L.append('| 文件 | 页 | 题 | 答案 | 题/页 | 说明 |')
L.append('|---|---|---|---|---|---|')
for r in sorted(zx + [x for x in non if x['kind'] != 'paper'], key=lambda x: -(int(x['npages'] or 0))):
    pp = '-' if not r['npages'] or not r['nq'] else '%.2f' % (int(r['nq']) / int(r['npages']))
    L.append('| %s | %s | %s | %s | %s | %s |' % (r['name'], r['npages'], r['nq'], r['nans'], pp, r['why'][:30]))

L.append('\n## 六、下一步\n')
L.append('- 15 卷可入库：按「新增卷」整卷写入（名字加「（新增·七下）」），重复题按指纹标 `pickable=0`，不动库内旧卷。')
L.append('- 11 卷需确认：6 卷答案段本身缺答案（原文只给了部分答案），3 卷题号跳号/重复 1–2 处，2 卷专项题集解析不足——重解或人工核后再定。')
L.append('- 3 份整本必刷题（190–233MB）不进本批，需要另走整书解析。\n')

out = r'E:\jin\七下数学_解析报告_%s.md' % ts
open(out, 'w', encoding='utf-8').write('\n'.join(L))
print('报告 ->', out)

shutil.copy(f, r'E:\jin\七下数学_逐卷判定_%s.csv' % ts)
shutil.copy(df, r'E:\jin\七下数学_差异明细_%s.csv' % ts)
print('CSV 已复制到 E:\\jin')
print('可入库 %d 卷 / 题 %d / 答案 %d' % (len(ok), nq, na))
