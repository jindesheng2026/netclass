# -*- coding: utf-8 -*-
import os, sys
ROOT = r"E:\jin\netclass"
MEDIA = os.path.join(ROOT, "data", "media")
rid = sys.argv[1]
d = os.path.join(MEDIA, rid)
if not os.path.isdir(d):
    print("目录缺失", d); sys.exit()
fs = sorted(os.listdir(d))
print("文件总数", len(fs))
for fn in fs:
    p = os.path.join(d, fn)
    sz = os.path.getsize(p)
    mark = " <== 396" if "396" in fn else ""
    print("  %s %dB%s" % (fn, sz, mark))
