import os
from PIL import Image
B=r"E:\jin\netclass\data\media\742217"
OUT=r"E:\jin\netclass\data\export"
for f in ("p742217_119.wmf","p742217_120.wmf","p742217_126.wmf","p742217_142.wmf"):
    p=os.path.join(B,f)
    with open(p,"rb") as fh: head=fh.read(8)
    print(f, head)
    try:
        im=Image.open(p); im.load()
        big=im.resize((im.width*8, im.height*8), Image.LANCZOS)
        o=os.path.join(OUT, f.replace(".wmf","_x8.png")); big.save(o); print("  →",o,big.size)
    except Exception as e: print("  PIL err",e)
