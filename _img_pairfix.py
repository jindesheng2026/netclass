# -*- coding: utf-8 -*-
"""缺失图按文件名前缀 p<N>_ 定位源目录并复制到本题卷目录（不删不改库）"""
import sys, os, re, collections, shutil
sys.path.insert(0, r"E:\jin\netclass")
import db

IMG = re.compile(r"【IMG:([^】]+)】")
PN = re.compile(r"^p(\d+)_")
BASE = r"E:\jin\netclass\data\media"
APPLY = "--apply" in sys.argv
COND = "options like '%【IMG:%' or answer like '%【IMG:%' or analysis like '%【IMG:%' or stem like '%【IMG:%'"
COLS = ("stem", "options", "answer", "analysis")
st = collections.Counter(); done = 0

with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    cur = 0
    while True:
        rows = conn.execute("select id,resource_id,stem,options,answer,analysis from questions "
                            "where id>? and (%s) order by id limit 5000" % COND, (cur,)).fetchall()
        if not rows:
            break
        for r in rows:
            cur = r[0]; rid = r[1]
            for i, c in enumerate(COLS):
                for f in IMG.findall(r[i + 2] or ""):
                    fn = os.path.basename(f)
                    if os.path.exists(os.path.join(BASE, str(rid), fn)):
                        continue
                    m = PN.match(fn)
                    if not m:
                        st["无前缀"] += 1; continue
                    src = os.path.join(BASE, m.group(1), fn)
                    if os.path.exists(src):
                        st["前缀命中"] += 1
                        if APPLY:
                            dd = os.path.join(BASE, str(rid))
                            os.makedirs(dd, exist_ok=True)
                            shutil.copy2(src, os.path.join(dd, fn)); done += 1
                    else:
                        st["彻底无"] += 1
        print("…id=%d  命中 %d 复制 %d" % (cur, st["前缀命中"], done), flush=True)

print("统计", dict(st), "已复制", done)
