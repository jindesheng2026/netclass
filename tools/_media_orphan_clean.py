# -*- coding: utf-8 -*-
"""清理 data\media 下孤儿目录（rid 已不在 resources）
用法: python _media_orphan_clean.py dry|run
run 前先写清单 CSV
"""
import os, sys, sqlite3, shutil, time, csv

MODE = (sys.argv[1] if len(sys.argv) > 1 else 'dry').lower()
DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
LIST = r"E:\jin\netclass\data\export\_media_orphan_20261206.csv"

con = sqlite3.connect(DB)
alive = set(r[0] for r in con.execute("select id from resources"))
con.close()

t0 = time.time()
orphans = []
tot_size = tot_files = 0
for d in os.scandir(MEDIA):
    if not d.is_dir():
        continue
    try:
        rid = int(d.name)
    except ValueError:
        continue
    if rid in alive:
        continue
    sz = nf = 0
    for root, dirs, files in os.walk(d.path):
        for f in files:
            fp = os.path.join(root, f)
            try:
                sz += os.path.getsize(fp); nf += 1
            except OSError:
                pass
    orphans.append((rid, nf, sz))
    tot_files += nf
    tot_size += sz

print("孤儿目录 %d 个，文件 %d 个，%.1f MB  扫描 %.0fs" % (len(orphans), tot_files, tot_size/1048576.0, time.time()-t0))

if MODE != 'run':
    print("dry 模式，未删除。加 run 执行。")
    for r in orphans[:5]:
        print("   ", r)
    sys.exit(0)

with open(LIST, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['resource_id', 'files', 'bytes', 'MB'])
    for rid, nf, sz in sorted(orphans):
        w.writerow([rid, nf, sz, round(sz/1048576.0, 2)])
print("清单已写 %s" % LIST)

t = time.time()
done = 0; freed = 0; fail = []
for rid, nf, sz in orphans:
    p = os.path.join(MEDIA, str(rid))
    try:
        shutil.rmtree(p)
        done += 1; freed += sz
    except Exception as e:
        fail.append((rid, str(e)[:60]))
    if done % 2000 == 0 and done:
        print("  已删 %d 个，释放 %.1f GB，%.0fs" % (done, freed/1073741824.0, time.time()-t), flush=True)

print("\n删除完成 %d 个目录，释放 %.1f GB，用时 %.0fs" % (done, freed/1073741824.0, time.time()-t))
if fail:
    print("失败 %d 个:" % len(fail))
    for x in fail[:10]: print("   ", x)
con2 = None
# 复核
left = 0
for d in os.scandir(MEDIA):
    if d.is_dir():
        try: rid = int(d.name)
        except ValueError: continue
        if rid not in alive: left += 1
print("复查：仍存在孤儿目录 %d 个" % left)
