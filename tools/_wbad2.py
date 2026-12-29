import os,random
lines=[l.strip() for l in open(r"E:\jin\netclass\data\export\_wmf_list2.txt",encoding="utf-8") if l.strip()]
nofile=[p for p in lines if not os.path.exists(p)]
badpng=[p for p in lines if os.path.exists(p) and not os.path.exists(p[:-4]+".png")]
print("wmf 缺失:",len(nofile),"  wmf 在但没转出:",len(badpng))
for p in random.sample(nofile,min(4,len(nofile))):
    print("  [缺] ",os.path.basename(p))
for p in random.sample(badpng,min(6,len(badpng))):
    print("  [失败]",os.path.basename(p),os.path.getsize(p),"字节")
