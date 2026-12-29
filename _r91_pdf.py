# -*- coding: utf-8 -*-
import fitz, os, sys
os.chdir(r"E:\jin\netclass")
path=sys.argv[1]; kw=sys.argv[2]
doc=fitz.open(path)
print("pages",doc.page_count)
for i,page in enumerate(doc):
    t=page.get_text()
    if kw in t:
        print(f"-- hit page {i+1}")
        for line in t.splitlines():
            if kw in line or any(x in line for x in ["立方根","平方根","答案","解析"]):
                print("  ",line)
doc.close()
