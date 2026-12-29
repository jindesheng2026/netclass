# -*- coding: utf-8 -*-
import io
p = r"E:\jin\netclass\tools\pdf_rescue_run.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace('clip=pymupdf.Rect(x0 - 2, yy0 - 2, x1 + 2, yy1 + 2)',
              'clip=pymupdf.Rect(x0 - 10, yy0 - 3, x1 + 10, yy1 + 3)')
s = s.replace('''            new = (b["pre"] + " " + " ".join("【IMG:%s】" % n for n in names)''',
'''            new = (b["pre"] + " " + "\\n".join("【IMG:%s】" % n for n in names)''')
io.open(p, "w", encoding="utf-8").write(s)
print("pad", s.count("x0 - 10"), "nl", s.count('"\\n".join'))
