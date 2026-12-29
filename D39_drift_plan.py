# -*- coding: utf-8 -*-
import os, sys, csv, sqlite3, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
rows=list(csv.reader(open(os.path.join(ROOT,'scratch','D39','D_drift_class.csv'),encoding='utf-8-sig')))[1:]

def grade_of(p):
    for g in ['七年级','八年级','九年级','六年级']:
        if g in p: return g
    return ''
def pick(registered, hits):
    g=grade_of(registered)
    # 优先级目录
    def pri(h):
        if g and g in h:
            if '专项训练' in h: return 0
            if '单元测试' in h: return 1
            if '单元测验卷' in h: return 2
            if '压轴题' in h: return 3
            if '曹老师' in h: return 4
            return 5
        if '专项训练' in h: return 6
        if '单元测试' in h: return 7
        if '单元测验卷' in h: return 8
        if '压轴题' in h: return 9
        return 10
    return sorted(hits, key=pri)[0]

plan=[]
for r in rows:
    bucket,rid,qcnt,ans,reg,hit=r[0],r[1],r[2],r[3],r[4],r[5]
    if bucket=='NONE': continue
    hits=hit.split(' || ')
    chosen=hits[0] if bucket=='UNIQ' else pick(reg,hits)
    if not os.path.exists(chosen): continue
    plan.append((bucket,rid,qcnt,ans,reg,chosen,len(hits)))

print('待修卷',len(plan),' 其中唯一',sum(p[0]=='UNIQ' for p in plan),' 多副本',sum(p[0]=='MULTI' for p in plan))
for p in plan[:8]:
    print('\n[%s] rid%s 题%s 副本%s'%(p[0],p[1],p[2],p[6]))
    print('  旧:',p[4][-60:])
    print('  新:',p[5])
with open(os.path.join(ROOT,'scratch','D39','D_drift_plan.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['bucket','rid','qcount','with_ans','old_path','new_path','nhits'])
    for p in plan: w.writerow(p)
