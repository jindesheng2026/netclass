# -*- coding: utf-8 -*-
import csv, io, sys, os, hashlib, collections
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
MEDIA=r'E:\jin\netclass\data\media'
wm=list(csv.reader(open(r'E:\jin\netclass\data\export\_d508w_水印总集_20261218.csv',encoding='utf-8-sig')))[1:]
md5map=collections.defaultdict(list)
miss=0
for rid,fn,cl,wh,src in wm:
    p=os.path.join(MEDIA,rid,fn)
    if not os.path.exists(p): miss+=1; continue
    h=hashlib.md5(open(p,'rb').read()).hexdigest()
    md5map[h].append((rid,fn,cl,wh))
print('总集',len(wm),'缺失',miss,'去重md5',len(md5map))
# 按簇统计 md5 数
cl_md5=collections.defaultdict(set)
for h,items in md5map.items():
    cl_md5[items[0][2]].add(h)
for k,v in cl_md5.items(): print('  ',k,'md5数',len(v))
# 写 md5 清单
with open(r'E:\jin\netclass\data\export\_d508w_水印md5清单.txt','w',encoding='utf-8') as fp:
    for h in sorted(md5map): fp.write(h+'\n')
print('已写 md5 清单')
# 体积×md5 一致性：每簇 md5 是否单一体积
for h,items in list(md5map.items())[:3]:
    print('  样例',h,items[0])
