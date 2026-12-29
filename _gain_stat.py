import csv
p=r'E:\jin\netclass\data\export\回切收益_抽样_20261213.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
def I(x): return int(float(x or 0))
print('已跑', len(rows), '卷')
same=sum(1 for r in rows if I(r['库题数'])==I(r['新题数']))
up=sum(1 for r in rows if I(r['新题数'])>I(r['库题数']))
dn=sum(1 for r in rows if I(r['新题数'])<I(r['库题数']))
print('题数 相同%d 增加%d 减少%d' % (same, up, dn))
print('串题 库%d -> 新%d' % (sum(I(r['库串题']) for r in rows), sum(I(r['新串题']) for r in rows)))
print('尾节 库%d -> 新%d' % (sum(I(r['库尾节']) for r in rows), sum(I(r['新尾节']) for r in rows)))
print('总题 库%d -> 新%d' % (sum(I(r['库题数']) for r in rows), sum(I(r['新题数']) for r in rows)))
print('短残 新%d' % sum(I(r['新短残']) for r in rows))
print('平均均长 库%.0f -> 新%.0f' % (sum(I(r['库均长']) for r in rows)/len(rows), sum(I(r['新均长']) for r in rows)/len(rows)))
print('用时中位 %.1fs' % sorted(float(r['用时']) for r in rows)[len(rows)//2])
import collections
print('\n涨幅前6:')
for r in sorted(rows, key=lambda x:-(I(x['新题数'])-I(x['库题数'])))[:6]:
    print('  rid=%s %s 库%s→新%s 均长%s→%s' % (r['rid'], r['name'][:26], r['库题数'], r['新题数'], r['库均长'], r['新均长']))
print('\n降幅前6:')
for r in sorted(rows, key=lambda x:I(x['新题数'])-I(x['库题数']))[:6]:
    print('  rid=%s %s 库%s→新%s 均长%s→%s' % (r['rid'], r['name'][:26], r['库题数'], r['新题数'], r['库均长'], r['新均长']))
