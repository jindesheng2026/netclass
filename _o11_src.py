import docx, sys
p = r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学一模试卷\数学（南京卷02）.docx"
d = docx.Document(p)
for i, para in enumerate(d.paragraphs):
    t = para.text
    if "正五边形ABCDE" in t or "CAF" in t:
        print("=" * 40, "para", i)
        print(repr(t))
        print("runs:", [r.text for r in para.runs])
