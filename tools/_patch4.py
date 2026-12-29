# -*- coding: utf-8 -*-
import io
p = r"E:\jin\netclass\tools\pdf_rebuild.py"
s = io.open(p, encoding="utf-8").read()
# 裁图矩形左右各留 10pt 保险
s = s.replace('b["pg"].get_pixmap(clip=pymupdf.Rect(x0 - 2, yy0 - 2, x1 + 2, yy1 + 2), dpi=300).save(',
              'b["pg"].get_pixmap(clip=pymupdf.Rect(x0 - 10, yy0 - 3, x1 + 10, yy1 + 3), dpi=300).save(')
# 多张公式图之间换行，避免并排挤在一行
s = s.replace('''        new = (b["pre"] + " " + " ".join("【IMG:%s】" % n for n in names)
               + (" " + b["post"] if b["post"] else "")).strip()''',
'''        new = (b["pre"] + " " + "\\n".join("【IMG:%s】" % n for n in names)
               + (" " + b["post"] if b["post"] else "")).strip()''')
io.open(p, "w", encoding="utf-8").write(s)
print("patched", s.count('x1 + 10'), s.count('"\\n".join'))

p2 = r"E:\jin\netclass\tools\pdf_clean.py"
s2 = io.open(p2, encoding="utf-8").read()
s2 = s2.replace("FOOT = re.compile(r'冀教|期末真题|百题大通关|第\\s*\\d+\\s*页|共\\s*\\d+\\s*页')",
                "FOOT = re.compile(r'冀教|期末真题|百题大通关|第\\s*\\d+\\s*页|共\\s*\\d+\\s*页|学生版|教师版|解析版|模拟卷\\d*|期末卷\\d*|期中卷\\d*')")
io.open(p2, "w", encoding="utf-8").write(s2)
print("clean patched", s2.count("学生版"))
