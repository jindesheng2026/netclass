import sys; sys.stderr=open('nul','w')
import fitz
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\八下数学期中试卷-26春\【北师】8下数学期中卷.pdf'
d=fitz.open(p)
t=d[2].get_text('text')
print(repr(t[:2200]))
d[2].get_pixmap(dpi=175).save(r'E:\jin\netclass\data\export\_p738216_3.png')
print('saved3')
