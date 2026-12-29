import pymupdf as fitz, re
P=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\人教版\【人教】八上数学一课一练-新版\17.2 用公式法分解因式（分层练习）.pdf"
d=fitz.open(P)
stu="".join(d[i].get_text() for i in range(9))
sol="".join(d[i].get_text() for i in range(9,35))
def marks(t):
    out=[]
    for m in re.finditer(r"(基础过关练|拓展培优练|题型[一二三四五六七八九十]|【答案】)", t):
        out.append((m.start(), m.group()))
    return out
print("学生版标记:")
for p,g in marks(stu)[:60]: print(" ",p,repr(g))
print("学生版题号:")
for m in re.finditer(r"\n\s*(\d{1,2})．", stu): print("  Q", m.group(1), m.start())
print("解析版标记:")
for p,g in marks(sol)[:80]: print(" ",p,repr(g))
