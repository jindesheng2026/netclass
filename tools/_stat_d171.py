import csv, collections
rows = list(csv.reader(open(r"E:\jin\netclass\data\export\小图_如图题_20261206.csv", encoding='utf-8-sig')))[1:]
hit = [(q,rid,int(w),int(h)) for q,rid,w,h in rows if 120 <= int(w) < 300 and int(h) >= 80 and int(h)/float(int(w)) >= 0.35]
print("本次放宽后新按插图显示（题干带如图、120-299 宽）：", len(hit))
c = collections.Counter()
for _,_,w,h in hit:
    c['120-179' if w<180 else ('180-239' if w<240 else '240-299')] += 1
print(dict(c))
