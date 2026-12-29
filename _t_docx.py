import zipfile, re
p=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\广东省深圳市福田区2021-2022学年八年级下学期期中数学试题（解析版）.docx"
z=zipfile.ZipFile(p)
print([n for n in z.namelist() if "document" in n][:5])
x=z.read("word/document.xml").decode("utf-8","ignore")
print("xml len",len(x))
print("oMath 数:",x.count("<m:oMath"))
i=x.find("垂直平分")
print("命中位置",i)
seg=x[max(0,i-1500):i+600]
# 提取可见文本
txt=re.sub(r"<[^>]+>","",seg)
print("去标签文本:",txt[:300])
print()
print("附近 m:t 片段:")
for m in re.finditer(r"<m:t[^>]*>([^<]*)</m:t>", x[max(0,i-2000):i+800]):
    print("  ",repr(m.group(1)))
