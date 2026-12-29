# -*- coding: utf-8 -*-
import os, sys, io, zipfile, re
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
md=r"E:\jin\netclass\data\media\733699"
for f in sorted(os.listdir(md)):
    if f[:9] in ("p733699_193","p733699_194","p733699_195","p733699_196"):
        print(f, os.path.getsize(os.path.join(md,f)))
p=r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2023年中考数学（知识点＋真题练习）\2023中考数学必刷真题考点分类专练（34个专题）\专题28 概率（共60题）.docx"
print("docx exists", os.path.exists(p))
z=zipfile.ZipFile(p); xml=z.read("word/document.xml").decode("utf-8","replace")
paras=re.split(r"</w:p>", xml)
def text(para): return "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", para, re.S))
for i,para in enumerate(paras):
    t=text(para)
    if "大庆" in t or ("卡片" in t and "奇数" in t):
        blips=re.findall(r"r:embed=\"(rId\d+)\"", para)
        print(f"[{i}] imgs={blips} text={t!r}")
z.close()
