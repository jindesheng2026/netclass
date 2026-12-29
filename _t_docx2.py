import zipfile, re
p=r"D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\广东省深圳市福田区2021-2022学年八年级下学期期中数学试题（解析版）.docx"
x=zipfile.ZipFile(p).read("word/document.xml").decode("utf-8","ignore")
print("oMath:",x.count("<m:oMath"))
print("Equation.DSMT4:",x.count("Equation.DSMT4"))
print("Equation.3:",x.count("Equation.3"))
print("OLEObject:",x.count("<o:OLEObject"))
print("v:imagedata:",x.count("v:imagedata"))
