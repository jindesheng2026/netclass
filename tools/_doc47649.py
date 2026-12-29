import os, sys
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import textkit
src = r"D:\资料库\01 教学资源\小学\四年级\数学\统考真题\期中\小学四年级上册期中考试数学试卷3  北师大新版（含答案）.doc"
print("存在", os.path.exists(src))
pdf = textkit.convert_doc(src, r"E:\jin\netclass\data\_doc2pdf")
print("pdf:", pdf)
lines, imgs = textkit.extract_text_lines(pdf)
print("行数", len(lines))
for i, l in enumerate(lines):
    if "量一量" in l or "量出" in l:
        for j in range(max(0,i-3), min(len(lines), i+4)):
            print("  [%d] %s" % (j, lines[j][:100]))
        print("  ...")
