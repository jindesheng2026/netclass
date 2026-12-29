import csv
p=r'E:\jin\netclass\data\export\回切收益_抽样_20261213.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
def I(x): return int(float(x or 0))
r2=[r for r in rows if I(r['库题数'])>0 and I(r['新题数'])*1.0/I(r['库题数'])>=2]
r15=[r for r in rows if I(r['库题数'])>0 and 1.5<=I(r['新题数'])*1.0/I(r['库题数'])<2]
r8=[r for r in rows if I(r['库题数'])>0 and 0.8<=I(r['新题数'])*1.0/I(r['库题数'])<1.5]
r6=[r for r in rows if I(r['库题数'])>0 and I(r['新题数'])*1.0/I(r['库题数'])<0.8]
print('已跑',len(rows))
print('新>=2倍 %d 卷 (%.0f%%)' % (len(r2), len(r2)*100.0/len(rows)))
print('1.5~2倍 %d 卷' % len(r15))
print('0.8~1.5倍（基本稳定）%d 卷 (%.0f%%)' % (len(r8), len(r8)*100.0/len(rows)))
print('<0.8倍 %d 卷' % len(r6))
print('>=2倍组：库均题%.1f -> 新均题%.1f' % (sum(I(r['库题数']) for r in r2)*1.0/len(r2), sum(I(r['新题数']) for r in r2)*1.0/len(r2)))
print('>=2倍组 库均长%.0f -> 新均长%.0f' % (sum(I(r['库均长']) for r in r2)*1.0/len(r2), sum(I(r['新均长']) for r in r2)*1.0/len(r2)))
print('稳定组 均长 %.0f -> %.0f' % (sum(I(r['库均长']) for r in r8)*1.0/len(r8), sum(I(r['新均长']) for r in r8)*1.0/len(r8)))
open(r'E:\jin\netclass\data\export\回切收益_暴涨卷_20261213.csv','w',encoding='utf-8-sig').write('rid,name,库题数,新题数,倍数,库均长,新均长\n'+'\n'.join('%s,%s,%s,%s,%.1f,%s,%s'%(r['rid'],r['name'],r['库题数'],r['新题数'],I(r['新题数'])*1.0/max(I(r['库题数']),1),r['库均长'],r['新均长']) for r in r2))
print('暴涨卷清单已写')
