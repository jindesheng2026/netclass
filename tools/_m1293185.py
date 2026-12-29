import sys, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
import os
os.chdir(r"E:\jin\netclass")
import app
names = ["p27677_063", "p27677_064", "p27677_065", "p27677_066", "p27677_067",
         "p27677_068", "p27677_069", "p27677_070", "p27677_071", "p27677_072", "p27677_073"]
for n in names:
    for ext in (".wmf", ".png"):
        fn = n + ext
        try:
            sz = app._img_size(1293185, fn)
            px = app._img_px(1293185, fn)
            k = app._img_kind(1293185, fn)
            ink = app._img_ink(1293185, fn)
            print("%-18s size=%s px=%s kind=%s ink=%s" % (fn, sz, px, k, ink))
        except Exception as e:
            pass
