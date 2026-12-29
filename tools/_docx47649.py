import os, sys, zipfile, re
os.chdir(r"E:\jin\netclass")
docx = r"E:\jin\netclass\data\_doc2pdf\d348007d1a71.docx"
print("docx 存在", os.path.exists(docx))
with zipfile.ZipFile(docx) as z:
    xml = z.read("word/document.xml").decode("utf-8", "ignore")
# 粗提段落文本
paras = re.findall(r"<w:p[ >].*?</w:p>", xml, re.S)
for p in paras:
    t = "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", p, re.S))
    if "量一量" in t:
        print("段落原文:", repr(t))
        print("长度", len(t))
