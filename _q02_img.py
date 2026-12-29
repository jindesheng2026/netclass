import os, struct
from PIL import Image
d = r"E:\jin\netclass\data\media\734535"
for fn in ("p734535_p46_3.png","p734535_p46_1.png","p734535_p47_2.png"):
    p = os.path.join(d, fn)
    if os.path.exists(p):
        im = Image.open(p)
        print(fn, im.size, os.path.getsize(p))
    else:
        print(fn, "MISSING")
