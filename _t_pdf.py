import fitz, unicodedata, collections
p=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\冀教版\【冀教】八上数学一课一练-新版\15.1 二次根式（分层练习）.pdf"
d=fitz.open(p)
print("pages",d.page_count)
allch=collections.Counter()
for i,pg in enumerate(d):
    t=pg.get_text()
    if "实数m" in t or "2024-m" in t:
        print(f"### page {i+1} 命中")
        seg=t[t.find("2024"):t.find("2024")+400]
        print(repr(seg))
        for ch in t: allch[ch]+=1
        break
# 整卷所有字符里 √ 和其他非常规符号
sq=0; other=collections.Counter()
for pg in d:
    t=pg.get_text()
    sq += t.count("\u221a")
    for ch in t:
        if ch in "\u221a\u00b2\u00b3\u2070\u2074\u2075":
            other[ch]+=1
print("全卷 U+221A 计数:", sq)
print("上标字符计数:", dict(other))
# 字体清单
fonts=set()
for pg in d:
    for f in pg.get_fonts(full=True):
        fonts.add(f[3])
print("字体:", fonts)
