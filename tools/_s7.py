import sys; sys.stderr=open('nul','w')
import fitz,re
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\八下数学期中试卷-26春\【北师】8下数学期中卷.pdf'
d=fitz.open(p)
for xref in (29,34,42,72,136):
    tu=d.xref_get_key(xref,'ToUnicode')
    if tu[0]!='xref': print(xref,'no tu',tu); continue
    tx=int(tu[1].split()[0])
    buf=d.xref_stream(tx)
    s=buf.decode('latin-1')
    print('=== 字体',xref,'ToUnicode流',tx,'长度',len(s))
    print(s[:900].replace('\n',' ⏎ '))
    print('...')
