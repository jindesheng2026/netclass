import csv, re
from collections import Counter
rows = list(csv.DictReader(open(r'E:\jin\netclass\data\待解析_语文英语_严格.csv', encoding='utf-8-sig')))
for sj in ('语文','英语'):
    sub=[r for r in rows if r['subject']==sj]
    print('=== %s %d 卷，按目录前2层:' % (sj, len(sub)))
    c=Counter()
    for r in sub:
        parts=(r['path'] or '').split('\\')
        c['\\'.join(parts[-3:-1]) if len(parts)>=3 else r['path']] += 1
    for k,v in c.most_common(10): print('   %3d  %s' % (v,k))
    print('   名字含「训练/复习/练习/专题/汇编」:', sum(1 for r in sub if re.search(r'训练|复习|练习|专题|汇编|精选|突破|精练', r['name'])))
    for r in sub[:6]: print('     *', r['name'][:70])
