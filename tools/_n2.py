import sys; sys.stderr=open('nul','w')
import fitz,re
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\八下数学期中试卷-26春\【北师】8下数学期中卷.pdf'
d=fitz.open(p); print('pages',d.page_count)
for i in range(d.page_count):
    t=d[i].get_text('text')
    if '有缘组合' in t:
        print('== page',i+1)
        j=t.find('有缘组合')
        print(repr(t[max(0,j-200):j+900]))
        d[i].get_pixmap(dpi=180).save(r'E:\jin\netclass\data\export\_p738216_%d.png'%(i+1))
        print('saved',i+1)
