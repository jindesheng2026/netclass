import sys, io, re, pymupdf
sys.path.insert(0, r"E:\jin\netclass")
from fontTools.ttLib import TTFont
P=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\浙教（数学）\新七上数学一课一练（浙教版）\5.1 认识方程（分层练习）.pdf"
doc=pymupdf.open(P)
def build_g2u(page, doc):
    g2u={}
    for f in page.get_fonts(full=True):
        xref, basefont = f[0], f[3]
        try:
            buf=doc.extract_font(xref)[3]
            tt=TTFont(io.BytesIO(buf), fontNumber=0, lazy=False)
            cmap=tt.getBestCmap() or {}; order=tt.getGlyphOrder()
        except Exception: continue
        n2u={v:k for k,v in cmap.items()}
        m={}
        for gid,name in enumerate(order):
            u=n2u.get(name)
            if u is not None: m[gid]=u
        if m: g2u[basefont]=m
    return g2u
def page_lines(page, doc, g2u):
    groups={}
    for sp in page.get_texttrace():
        fn=sp.get('font') or ''
        base=next((k for k in g2u if k.endswith(fn) or fn.endswith(k)), None)
        for (uni,gid,org,bbox) in sp.get('chars') or ():
            u=uni or 0
            ch=chr(u) if 0<u<0x110000 and not (0xD800<=u<=0xDFFF) else u'\ufffd'
            if (u==0xFFFD or 0xD800<=u<=0xDFFF or 0xE000<=u<=0xF8FF or u==0) and base:
                cand=g2u[base].get(gid)
                if cand: ch=chr(cand)
            groups.setdefault(round(org[1]/3.5),[]).append((org[0],ch))
    return [(k,''.join(c for _,c in sorted(groups[k]))) for k in sorted(groups)]
pg=doc[0]; g2u=build_g2u(pg,doc)
print("fonts",list(g2u.keys()))
for k,t in page_lines(pg,doc,g2u)[:25]: print(k,repr(t))
