import sys
sys.stderr=open('nul','w')
import fitz
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\华师版-新版\【华师】八下数学一课一练-新版\15.4 零指数幂与负整数指数幂（分层练习）.pdf'
d=fitz.open(p)
print('pages',d.page_count)
for i in range(d.page_count):
    t=d[i].get_text('text')
    if '求证' in t or ('已知' in t and 'A' in t):
        print('--- page',i+1,'命中')
        print(t[:1400])
        d[i].get_pixmap(dpi=170).save(r'E:\jin\netclass\data\export\_p738324_%d.png'%(i+1))
        break
