import sys,csv
sys.stderr=open('nul','w')
import fitz
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\苏科版-新版\【苏科】八下数学单元检测-新版\第11章 二次根式（基础卷）.pdf'
d=fitz.open(p)
for i in (1,2):
    d[i].get_pixmap(dpi=170).save(r'E:\jin\netclass\data\export\_p738486_%d.png'%(i+1))
    print('--- page',i+1)
    print(d[i].get_text('text')[:1200])
rows=list(csv.DictReader(open(r'E:\jin\netclass\data\export\根式_整卷根号丢失_20261205.csv',encoding='utf-8-sig')))
print('738486 在清单:', any(r['卷id']=='738486' for r in rows), '共',len(rows),'卷')
