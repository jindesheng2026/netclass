import sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import textkit
p = r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2025年中考数学（知识点＋练习））\2025中考数学一轮复习讲练测（二）\微专题14 与圆有关的实际应用题.pdf"
print(os.path.exists(p), p)
lines, media = textkit.extract_text_lines(p)
print("lines", len(lines), "media", len(media) if media else 0)
for i, ln in enumerate(lines):
    t = ln if isinstance(ln, str) else getattr(ln, "text", str(ln))
    if "胶皮" in t or "128" in t or "16" in t and "3" in t:
        print(i, repr(t[:120]))
