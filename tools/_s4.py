import sys; sys.stderr=open('nul','w')
import fitz
try:
    import fontTools; print('fontTools OK', fontTools.version)
except Exception as e: print('fontTools 缺:',e)
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\八下数学期中试卷-26春\【北师】8下数学期中卷.pdf'
d=fitz.open(p)
seen=set()
for i in range(min(6,d.page_count)):
    for f in d.get_fonts(full=True):
        xref=f[0]
        if xref in seen: continue
        seen.add(xref)
        print(i+1,'xref',xref,'ext',f[1],'type',f[2],'base',f[3],'enc',f[5] if len(f)>5 else '')
print('--- 提取')
for xref in list(seen)[:12]:
    try:
        name,ext,typ,buf=d.extract_font(xref)
        print(xref,name,ext,typ,'len',len(buf) if buf else 0)
    except Exception as e: print(xref,'ERR',e)
