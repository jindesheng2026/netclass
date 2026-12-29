import sys
sys.stderr=open('nul','w')
import fitz
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\苏科版-新版\【苏科】八下数学单元检测-新版\第11章 二次根式（基础卷）.pdf'
d=fitz.open(p)
print('pages',d.page_count)
t=d[0].get_text('text')
print(t[:900])
d[0].get_pixmap(dpi=180).save(r'E:\jin\netclass\data\export\_p738486_1.png')
print('saved')
