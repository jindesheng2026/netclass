#!/usr/bin/env python3
"""D669 收尾：清理 D548 广告图孤儿文件（MD5=76c4656b…，134453 字节）。

先全量扫描 data/media 定位；逐个核对 DB 是否仍引用该文件名；
确认无引用后，先把全部文件复制到备份目录，再按每批 100 个删除并逐批核验。
默认 dry-run；--apply 才备份并删除。
"""
import datetime
import hashlib
import json
import os
import re
import shutil
import sqlite3
import sys

ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
import config  # noqa: E402

AD = "76c4656b8c7ba162ff6e64edb5e1b2c9"
SZ = 134453
BATCH = 100


LIST_CACHE = os.path.join(ROOT, "data", "backup", "ad_orphan_files.json")


def find_files():
    if os.path.exists(LIST_CACHE):
        return [tuple(x) for x in json.load(open(LIST_CACHE, encoding="utf-8"))]
    out = []
    for root, dirs, files in os.walk(config.MEDIA_DIR):
        rid = os.path.basename(root)
        for fn in files:
            p = os.path.join(root, fn)
            try:
                if os.path.getsize(p) != SZ:
                    continue
                with open(p, "rb") as f:
                    if hashlib.md5(f.read()).hexdigest() == AD:
                        out.append((rid, fn, p))
            except OSError:
                continue
    os.makedirs(os.path.dirname(LIST_CACHE), exist_ok=True)
    json.dump(out, open(LIST_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    return out


def db_refs(files):
    names = {fn for _r, fn, _p in files}
    needle = re.compile("|".join(re.escape(x) for x in names))
    con = sqlite3.connect(r"file:%s?mode=ro" % config.DB_PATH, uri=True)
    con.execute("PRAGMA busy_timeout=180000")
    refs = set()
    for qid, stem, ana, imgs in con.execute(
            """SELECT id,stem,analysis,images FROM questions
               WHERE images LIKE '%.jpeg%' OR stem LIKE '%.jpeg%' OR analysis LIKE '%.jpeg%'"""):
        s = (stem or "") + "\n" + (ana or "") + "\n" + (imgs or "")
        if needle.search(s):
            refs.add(qid)
    con.close()
    return refs


def main():
    apply = "--apply" in sys.argv
    files = find_files()
    print("命中广告孤儿候选 %d 份" % len(files))
    refs = db_refs(files)
    print("DB 仍引用题数:", len(refs), sorted(refs)[:10])
    # db_refs 返回 qid，再精确取出这些题引用过的 jpeg 文件名
    if refs:
        con = sqlite3.connect(r"file:%s?mode=ro" % config.DB_PATH, uri=True)
        qids = ",".join("?" * len(refs))
        used = set()
        for stem, ana, imgs in con.execute(
                "SELECT stem,analysis,images FROM questions WHERE id IN (%s)" % qids, tuple(refs)):
            used.update(re.findall(r"[\w-]+\.jpeg", (stem or "") + "\n" + (ana or "") + "\n" + (imgs or "")))
        con.close()
    else:
        used = set()
    orphans = [(r, fn, p) for r, fn, p in files if fn not in used]
    print("可清理无引用文件 %d 份（约 %.1f MB）" % (len(orphans), len(orphans) * SZ / 1048576.0))
    if not apply or not orphans:
        print("[dry-run] 未删。--apply 才备份并删除。")
        return
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bak = os.path.join(r"D:\备份\netclass", "ad_media_bak_" + ts)
    os.makedirs(bak, exist_ok=True)
    for i, (r, fn, p) in enumerate(orphans):
        # media/_e23tmp 下有 5 份同名副本，备份名带序号避免覆盖
        shutil.copy2(p, os.path.join(bak, "%04d_%s__%s" % (i, r, fn)))
        if (i + 1) % 200 == 0:
            print("  已备份 %d/%d" % (i + 1, len(orphans)), flush=True)
    assert sum(1 for _ in os.listdir(bak)) == len(orphans), "备份数量不一致，终止删除"
    print("备份完成:", bak)
    deleted = 0
    for i in range(0, len(orphans), BATCH):
        batch = orphans[i:i + BATCH]
        for _r, _fn, p in batch:
            os.remove(p)
        left = sum(1 for _r, _fn, p in batch if os.path.exists(p))
        assert left == 0, "批次删除不完整"
        deleted += len(batch)
        print("  已删 %d/%d 批，累计 %d" % (i // BATCH + 1, (len(orphans) + BATCH - 1) // BATCH, deleted), flush=True)
    print("完成：删除 %d 份孤儿广告图，备份在 %s" % (deleted, bak))


if __name__ == "__main__":
    main()
