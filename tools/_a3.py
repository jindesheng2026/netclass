import csv,io,collections
p=r'E:\jin\netclass\data\export\公式失效卷_分级_20261205.csv'
rows=[r for r in csv.DictReader(io.open(p,encoding='utf-8-sig')) if r['级别']=='A']
def f(x):
    try: return float(x)
    except: return 0.0
buck=collections.Counter(); q=collections.Counter()
for r in rows:
    pua=f(r['PUA%']); fffd=f(r['FFFD%'])
    if pua>=0.5 and fffd<0.5: k='纯PUA(Symbol类可解码)'
    elif fffd>=0.5 and pua<0.5: k='纯FFFD(真丢,需换源)'
    elif pua>=0.5 and fffd>=0.5: k='两者都高(混合)'
    else: k='都低(题级判据触发)'
    buck[k]+=1; q[k]+=int(r['题数'] or 0)
print('A 级 245 卷按字符失效类型分桶')
for k,v in buck.most_common(): print('  %-24s 卷 %3d  题 %5d'%(k,v,q[k]))
# 都低那批：靠题干断裂/选项塌陷/乱插° 触发
low=[r for r in rows if f(r['PUA%'])<0.5 and f(r['FFFD%'])<0.5]
print('都低样例：')
for r in low[:8]: print('  ',r['卷id'],r['卷名'][:40],'断裂',r['题干断裂'],'塌陷',r['选项塌陷'],'°',r['题干乱插°'])
