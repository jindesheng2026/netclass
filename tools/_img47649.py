import os, glob
from PIL import Image
for d in (r"E:\jin\netclass\data\media\47649", r"E:\jin\netclass\data\media_orig\47649", r"E:\jin\netclass\data\media_bak\47649"):
    print("==", d, os.path.exists(d))
    if os.path.exists(d):
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            try:
                im = Image.open(p); sz = im.size
            except Exception as e:
                sz = str(e)[:30]
            print("   ", f, os.path.getsize(p), sz)
