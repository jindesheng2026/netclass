import os,glob
d=r"E:\jin\netclass\data\media\26982"
names=[n for n in os.listdir(d)]
print("文件数:",len(names))
print([n for n in names if "x²" in n or "x³" in n][:10])
print([n for n in names if n.startswith("p26982_x2_")][:20])
print([n for n in names if n.startswith("p26982_x3_")])
