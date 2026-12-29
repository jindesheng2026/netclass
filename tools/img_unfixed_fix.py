# -*- coding: utf-8 -*-
"""img_head_unfixed 误标清理（D 类：标记闭合、引用文件都在）
判据（同时满足才清 flag）：
 1) 在池、active=1、flag=img_head_unfixed
 2) stem 含 【IMG:，且开标记数 == 闭括号数（无断头）
 3) 每个 【IMG:文件名】 在 media/<rid>/ 下真实存在
不满足的保留 flag（断头 / 无图引用 / 文件缺失）。
用法：python tools/img_unfixed_fix.py [--apply]
"""
import sqlite3, re, os, sys, csv, datetime

DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
APPLY = "--apply" in sys.argv
now = datetime.datetime.now().isoformat(timespec="seconds")
IMG = re.compile(r"【IMG:([^】]*)】")

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
con.row_factory = sqlite3.Row

rows = con.execute("""select q.id,q.resource_id,q.stem,f.detail from quality_flags f
 join questions q on q.id=f.qid where f.flag='img_head_unfixed' and f.active=1 and q.pickable=1""").fetchall()

ok, keep_close, keep_nofile, keep_broken = [], [], [], []
for r in rows:
    s = r["stem"] or ""
    opens = s.count("【IMG:")
    closes = s.count("】")
    if opens == 0:
        keep_nofile.append(r); continue
    if opens != closes:
        keep_broken.append(r); continue
    fns = IMG.findall(s)
    missing = [fn for fn in fns if not os.path.exists(os.path.join(MEDIA, str(r["resource_id"]), fn))]
    if missing:
        keep_nofile.append((r, missing)); continue
    ok.append(r)

print("在池 img_head_unfixed 总数", len(rows))
print("  D 类可清（闭合+文件在）", len(ok))
print("  保留：断头标记", len(keep_broken), "| 无图/文件缺失", len(keep_nofile))

os.makedirs(r"E:\jin\netclass\data\export", exist_ok=True)
fcsv = r"E:\jin\netclass\data\export\img_unfixed_fix_%s.csv" % datetime.datetime.now().strftime("%Y%m%d_%H%M")
with open(fcsv, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "verdict", "imgs"])
    for r in ok:
        w.writerow([r["id"], r["resource_id"], "clear", ",".join(IMG.findall(r["stem"] or ""))])
    for r in keep_broken:
        w.writerow([r["id"], r["resource_id"], "broken", ""])
    for r in keep_nofile:
        rr = r[0] if isinstance(r, tuple) else r
        w.writerow([rr["id"], rr["resource_id"], "nofile", ""])
print("清单", fcsv)

if APPLY:
    for r in ok:
        con.execute("""insert into _warn_bak (qid,field,old_len,old,at) values (?,?,?,?,?)""",
                    (r["id"], "flag", 1, r["detail"], now))
        con.execute("""update quality_flags set active=0 where qid=? and flag='img_head_unfixed'""", (r["id"],))
    con.commit()
    q1 = lambda s: con.execute(s).fetchone()[0]
    print("APPLY 清 flag", len(ok))
    print("在池", q1("select sum(pickable) from questions"),
          "| 在池带flag", q1("""select count(*) from quality_flags f join questions q on q.id=f.qid
           where f.active=1 and q.pickable=1"""))
con.close()