# -*- coding: utf-8 -*-
import csv, os
p=r'E:\jin\netclass\data\export\行切块吸附_更新明细_dry_20261213.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
print('明细', len(rows))
def cnt(k): return sum(1 for r in rows if r[k]=='Y')
for k in ['题干变','选项变','答案变','解析变']: print(k, cnt(k))
only_stem=sum(1 for r in rows if r['题干变']=='Y' and r['选项变']=='' and r['答案变']=='' and r['解析变']=='')
print('仅题干变', only_stem)
print('--- 前6条 ---')
for r in rows[:6]:
    print('rid=%s qid=%s seq=%s stem=%s' % (r['rid'],r['qid'],r['seq'],r['题干变']))
    print('  旧:', r['旧题干'][:90].replace('\n',' '))
    print('  新:', r['新题干'][:90].replace('\n',' '))
# 缓存图存在率
ok=0; miss=0
misslist=[]
for r in rows[:200]:
    f=r'E:\jin\netclass\data\media\review\%s_q%s.png'%(r['rid'],r['qid'])
    if os.path.exists(f): ok+=1
    else:
        miss+=1; misslist.append(r['rid'])
print('前200条 review 缓存 有',ok,'无',miss)
