import sys; sys.stderr=open('nul','w')
import fitz, io
from fontTools.ttLib import TTFont
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\八下数学期中试卷-26春\【北师】8下数学期中卷.pdf'
d=fitz.open(p)
fonts={}
for i in range(d.page_count):
    for f in d.get_page_fonts(i):
        fonts.setdefault(f[0],f)
print('字体数',len(fonts))
for xref,f in list(fonts.items())[:15]:
    print(xref,f[1],f[2],f[3],f[4] if len(f)>4 else '')
print('=== 解析')
for xref,(x1,ext,typ,base,name,enc) in list(fonts.items())[:15]:
    try:
        nm,e,t,buf=d.extract_font(xref)
    except Exception as ex:
        print(xref,base,'extract ERR',ex); continue
    if not buf: print(xref,base,'无buffer'); continue
    try:
        ft=TTFont(io.BytesIO(buf),lazy=True)
        cm=ft.getBestCmap() or {}
        order=ft.getGlyphOrder()
        puas=[(k,v) for k,v in cm.items() if 0xE000<=k<=0xF8FF]
        print('--',xref,base,'| glyphs',len(order),'| cmap',len(cm),'| PUA条目',len(puas))
        print('   glyph前12:',order[:12])
        if puas: print('   PUA样例:',[(hex(k),v) for k,v in puas[:10]])
        print('   0xF03D->',cm.get(0xF03D),'| 0xF056->',cm.get(0xF056),'| 0x3D->',cm.get(0x3D))
    except Exception as ex:
        print(xref,base,'解析失败',type(ex).__name__,ex)
