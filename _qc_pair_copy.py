# -*- coding: utf-8 -*-
"""配对卷目录错位：answer/stem 里的图名指向 rid+1（答案卷）目录，复制到本题卷目录"""
import sys, os, re, shutil
sys.path.insert(0, r"E:\jin\netclass")
import db

IMG = re.compile(r"【IMG:([^】]+)】")
BASE = r"E:\jin\netclass\data\media"
APPLY = "--apply" in sys.argv
rows = db.qall("select id,resource_id,stem,options,answer,analysis from questions where id in (select id from _qc_T20_bak)")
copied = still = nopair = 0
detail = []
for r in rows:
    for c in ("stem", "options", "answer", "analysis"):
        for f in IMG.findall(r[c] or ""):
            fn = os.path.basename(f)
            dst = os.path.join(BASE, str(r["resource_id"]), fn)
            if os.path.exists(dst):
                continue
            src = os.path.join(BASE, str(r["resource_id"] + 1), fn)
            if os.path.exists(src):
                detail.append((r["id"], r["resource_id"], fn, "rid+1"))
                if APPLY:
                    shutil.copy2(src, dst)
                copied += 1
            else:
                nopair += 1
                still += 1

print("可复制（rid+1 有）%d / 无处可找 %d" % (copied, nopair))
for d in detail[:5]:
    print("  ", d)
if APPLY:
    left = 0
    for r in rows:
        for c in ("stem", "options", "answer", "analysis"):
            for f in IMG.findall(r[c] or ""):
                if not os.path.exists(os.path.join(BASE, str(r["resource_id"]), os.path.basename(f))):
                    left += 1
    print("复核残留缺图 %d" % left)
else:
    print("dry（加 --apply 执行）")
