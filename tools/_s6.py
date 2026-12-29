import sys; sys.stderr=open('nul','w')
import fitz
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\八下数学期中试卷-26春\【北师】8下数学期中卷.pdf'
d=fitz.open(p)
for xref in (29,34,42,72,136):
    print('=== xref',xref,'| base',d.xref_get_key(xref,'BaseFont'))
    for key in ('Subtype','Encoding','ToUnicode','DescendantFonts','CIDToGIDMap'):
        try: print('  ',key,'=',d.xref_get_key(xref,key)[:1])
        except Exception as e: print('  ',key,'ERR',e)
