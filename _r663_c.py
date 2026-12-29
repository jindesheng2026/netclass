import pymupdf as fitz, re
p=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\浙教（数学）\新七上数学一课一练（浙教版）\5.1 认识方程（分层练习）.pdf"
d=fitz.open(p)
txt="".join(d[i].get_text() for i in range(6))
for m in re.finditer(r"题型[一二三四五六七八九十]\s*[^\n]{0,20}", txt): print("SEC", m.start(), repr(m.group()))
print("-"*60)
for m in re.finditer(r"\n\s*(\d{1,2})．", txt): print("Q", m.group(1), m.start())
