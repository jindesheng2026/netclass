import os
from PIL import Image
B=r"E:\jin\netclass\data\media\732715"
for f in ("p732715_p41_1.png","p732715_p42_2.png"):
    p=os.path.join(B,f)
    if os.path.exists(p):
        im=Image.open(p); print(f, im.size, im.mode)
    else: print(f,"不存在")
