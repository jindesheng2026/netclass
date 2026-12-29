# -*- coding: utf-8 -*-
import csv, glob, os
d=r"E:\jin\netclass\data\export"
f=sorted(glob.glob(os.path.join(d,"golden_fail_*.csv")))[-1]
rows=list(csv.DictReader(open(f,encoding="utf-8-sig")))
print("fail file:",os.path.basename(f),"n=",len(rows))
ids={r["qid"] for r in rows}
mine={1924192,1839234,2112066,1876826,2259555,2259493,2259571,2147359,1869262,1838921}
print("本轮题误入失败:",sorted(ids & mine))
