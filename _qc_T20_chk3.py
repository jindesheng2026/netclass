import os
for rid,fn in [(57168,"p57169_p4_1.png"),(56639,"p56640_p4_7.png"),(57259,"p57260_p4_1.png")]:
    base=r"E:\jin\netclass\data\media"
    print(rid,fn,"同目录:",os.path.exists(os.path.join(base,str(rid),fn)),
          "| rid+1:",os.path.exists(os.path.join(base,str(rid+1),fn)),
          "| rid+1目录:",os.path.isdir(os.path.join(base,str(rid+1))))
