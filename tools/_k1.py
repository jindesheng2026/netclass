import csv
base=r"E:\jin\netclass\data\export"
for f in ["kp按节_卷级映射_20261205.csv","kp按节_待核_20261205.csv","kp按节_未命中_20261205.csv","kp按节_冲突_20261205.csv","kp按节_扩词版映射_20261205.csv"]:
    rows=list(csv.reader(open(base+"\\"+f,encoding="utf-8-sig")))
    print("==",f,"行",len(rows)-1)
    print("   列",rows[0])
    for r in rows[1:4]: print("   ",r)
