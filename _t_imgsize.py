import os
from PIL import Image
d=r"E:\jin\netclass\data\media\26811"
fs=sorted(os.listdir(d))
print("文件数",len(fs))
ws=[];hs=[]
for f in fs[:60]:
    try:
        im=Image.open(os.path.join(d,f)); ws.append(im.width); hs.append(im.height)
    except Exception as e: print("ERR",f,e)
import statistics
print("w min/med/max:",min(ws),statistics.median(ws),max(ws))
print("h min/med/max:",min(hs),statistics.median(hs),max(hs))
for f in fs[:8]:
    im=Image.open(os.path.join(d,f)); print(f, im.width,"x",im.height)
