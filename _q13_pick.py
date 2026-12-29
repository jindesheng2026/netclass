import json, os
d = json.load(open(r"E:\jin\netclass\data\_q12_fig.json", encoding="utf-8"))
# 抽 6 张中等尺寸
pick = [x for x in d if 700<=x[3]<=2000 and x[4]>=150][:6]
for qid,rid,fn,w,h,ratio,ink in pick:
    p = rf"E:\jin\netclass\data\media\{rid}\{fn}"
    print(qid, rid, fn, w, h, os.path.exists(p))
