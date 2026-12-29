import csv,collections
rows=list(csv.reader(open(r'E:\jin\netclass\data\export\公式失效卷_分级_20261205.csv',encoding='utf-8-sig')))[1:]
pure=[]; mix=[]
for r in rows:
    lvl,rid,name,grade,subj,n,brk,opt,deg,pua,fffd=r[:11]
    try: p=float(pua); f=float(fffd)
    except: continue
    if p>0 and f==0: pure.append((rid,name,grade,subj,int(n),p))
    elif p>0 and f>0: mix.append((rid,name,p,f))
print('纯PUA卷',len(pure),'题',sum(x[4] for x in pure))
print('混合卷',len(mix))
print('纯PUA学科',collections.Counter(x[3] for x in pure))
print('--- 前8')
for x in pure[:8]: print(' ',x[0],x[1][:40],x[2],x[3],x[4],'PUA%.2f'%x[5])
with open(r'E:\jin\netclass\data\export\纯PUA卷_133_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['卷id','卷名','年级','学科','题数','PUA%'])
    for x in pure: w.writerow(x)
print('清单已落盘')
