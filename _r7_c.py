import os
from PIL import Image
B=r"E:\jin\netclass\data\media\743351"
for f in ("p743351_x11_4_54.png","p743351_x11_5_558.png","p743351_x11_6_559.png","p743351_x11_7_560.png"):
    im=Image.open(os.path.join(B,f)).convert("L")
    px=list(im.getdata()); nz=sum(1 for v in px if v<235)
    print(f, im.size, "非白像素占比 %.2f%%"%(100*nz/len(px)))
