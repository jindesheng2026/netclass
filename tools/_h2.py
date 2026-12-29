import sys
sys.stderr=open('nul','w')
import fitz
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\人教版-新版\【人教】八下数学一课一练-新版\23.3 一次函数与方程（组）、不等式（分层练习）.pdf'
d=fitz.open(p)
print('pages',d.page_count)
for i in range(min(3,d.page_count)):
    t=d[i].get_text('text')
    if '不等式组' in t or '观察图象' in t:
        d[i].get_pixmap(dpi=170).save(r'E:\jin\netclass\data\export\_p738189_%d.png'%(i+1))
        print('saved page',i+1)
        print(t[:1500])
        break
