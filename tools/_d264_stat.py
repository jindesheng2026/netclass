# -*- coding: utf-8 -*-
"""D264 结果统计：差异类型分布 + 关键卷逐条"""
import sys, os, re, csv, glob
sys.stdout.reconfigure(encoding='utf-8')

EXP = r'E:\jin\netclass\data\export'
f = sorted(glob.glob(os.path.join(EXP, 'D264_差异明细_*.csv')))[-1]
rep = sorted(glob.glob(os.path.join(EXP, 'D264_20卷报告_*.csv')))[-1]
print('明细 %s' % os.path.basename(f))

rows = list(csv.DictReader(open(f, encoding='utf-8-sig')))
print('明细行 %d' % len(rows))

per = {}
kinds = {}
for r in rows:
    rid = r['rid']
    per.setdefault(rid, []).append(r)
    for k in re.split(r'[；;]', r['差异类型']):
        k = re.sub(r'\(.*\)', '', k).strip()
        kinds[k] = kinds.get(k, 0) + 1
print('\n差异类型总分布：')
for k, v in sorted(kinds.items(), key=lambda x: -x[1]):
    print('  %-8s %d' % (k, v))

print('\n每卷明细条数（前 10）：')
for rid, rs in sorted(per.items(), key=lambda kv: -len(kv[1]))[:10]:
    kk = {}
    for r in rs:
        for k in re.split(r'[；;]', r['差异类型']):
            k = re.sub(r'\(.*\)', '', k).strip()
            kk[k] = kk.get(k, 0) + 1
    print('  %-6s %3d 条  %s' % (rid, len(rs), kk))

print('\n--- 45523 全部明细 ---')
for r in per.get('45523', []):
    print('  题号%s 相似%s %s | 新:%s | 库:%s / %s' % (r['卷面题号'], r['相似度'], r['差异类型'],
                                                    r['新解析题干'][:36], r['库题干'][:30], r['库答案'][:8]))

print('\n--- 56718 差异构成（答案卷驱动，库里无原卷）---')
kk = {}
for r in per.get('56718', []):
    for k in re.split(r'[；;]', r['差异类型']):
        k = re.sub(r'\(.*\)', '', k).strip()
        kk[k] = kk.get(k, 0) + 1
print('  %s' % kk)
for r in per.get('56718', [])[:6]:
    print('  题号%-4s %s | 新:%s -> %s | 库:%s -> %s' % (r['卷面题号'], r['差异类型'], r['新解析题干'][:26],
                                                    r['新答案'][:8], r['库题干'][:22], r['库答案'][:8]))

print('\n--- 报告摘要 ---')
rr = list(csv.DictReader(open(rep, encoding='utf-8-sig')))
print('%-8s %-6s %-6s %-10s %-5s %-5s %-6s %-5s %-6s %-6s %s' % ('rid', '卷型', '段', '序号', '新', '库', '回填', '对照', '判定', '结论', '差异'))
for r in rr:
    print('%-8s %-6s %-6s %-10s %-5s %-5s %-6s %-5s %-6s %-6s %s'
          % (r['rid'], r['卷型'], r['多份段数'], r['序号对应'], r['新题数'], r['库题数'],
             r['回填条数'], r['对上率'], r['判定'], r['结论'], r['差异条数']))
