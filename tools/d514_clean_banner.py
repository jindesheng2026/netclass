# -*- coding: utf-8 -*-
"""D514 水印彩条横幅清关联图 —— DRY 预览，不写库。
逐图判水印横幅：位图 h≤40、宽高比≥7、_img_color≥0.20。
banner_plus_fig：移除水印横幅、保留题图；banner_only：移除后 images 空，转缺图留档。
DRY=1 只统计；DRY=0 备份后写库（images + 题干/解析 IMG 标记同步移除）。
"""
import sqlite3, re, json, os, sys, time, csv
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
import app

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "app.db")
OUT = os.path.join(ROOT, "data", "export", "d514_clean_banner.csv")
OUT_LIST = os.path.join(ROOT, "data", "export", "d514_watermark_banner.csv")
DRY = os.environ.get("DRY", "1") == "1"

IMG_RE = re.compile(r"【IMG:([^】]+)】")


def is_banner(rid, fn):
    bw, bh = app._img_px(rid, fn)
    if not bh or bh > 40:
        return False
    if bw / float(bh) < 7:
        return False
    return app._img_color(rid, fn) >= 0.20


def main():
    if DRY:
        con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    else:
        con = sqlite3.connect(DB, timeout=120)
        con.execute("PRAGMA busy_timeout=300000")
        con.execute("""CREATE TABLE IF NOT EXISTS _d514_bak(
            id INTEGER, rid INTEGER, stem TEXT, images TEXT, ts TEXT)""")
    # 只处理 D514 清单内题，不做全库逐图解码
    cand = []
    with open(OUT_LIST, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            cand.append((int(r["id"]), int(r["rid"])))

    records = []
    n_banner_img = 0
    for qid, rid in cand:
        d = con.execute("SELECT stem,analysis,images FROM questions WHERE id=?", (qid,)).fetchone()
        if not d:
            continue
        stem, ana, imgs_raw = d[0] or "", d[1] or "", d[2] or "[]"
        try:
            imgs = json.loads(imgs_raw)
        except Exception:
            continue
        if not imgs:
            continue
        keep = [fn for fn in imgs if not is_banner(rid, fn)]
        banner = [fn for fn in imgs if fn not in keep]
        if not banner:
            continue
        n_banner_img += len(banner)
        tier = "banner_only" if not keep else "banner_plus_fig"
        new_stem, new_ana = stem, ana
        for fn in banner:
            new_stem = IMG_RE.sub(lambda m, fn=fn: "" if m.group(1) == fn else m.group(0), new_stem)
            new_ana = IMG_RE.sub(lambda m, fn=fn: "" if m.group(1) == fn else m.group(0), new_ana)
        records.append(dict(qid=qid, rid=rid, tier=tier, stem=stem, ana=ana,
                            imgs_raw=imgs_raw, keep=keep, new_stem=new_stem, new_ana=new_ana))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "rid", "tier", "nimg", "nbanner", "nfig", "stem"])
        for r in records:
            n0 = len(json.loads(r["imgs_raw"]))
            w.writerow([r["qid"], r["rid"], r["tier"], n0, n0 - len(r["keep"]),
                        len(r["keep"]), r["stem"][:34]])
    from collections import Counter
    print("D514 含水印横幅题:", len(records), Counter(r["tier"] for r in records),
          " 待删水印图:", n_banner_img, " DRY=", DRY)
    if DRY:
        con.close()
        return

    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    flags = []
    for r in records:
        con.execute("INSERT INTO _d514_bak VALUES(?,?,?,?,?)",
                    (r["qid"], r["rid"], r["stem"], r["imgs_raw"], ts))
        con.execute("UPDATE questions SET stem=?, analysis=?, images=? WHERE id=?",
                    (r["new_stem"], r["new_ana"], json.dumps(r["keep"], ensure_ascii=False), r["qid"]))
        detail = (r["tier"] + ";missing_fig:水印横幅移除后题图缺失，回源补图" if r["tier"] == "banner_only"
                  else r["tier"] + ";fig_kept:保留有效题图")
        flags.append((r["qid"], r["rid"], "watermark_banner", 2, detail, ts, "d514"))
    con.executemany("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
                        VALUES(?,?,?,?,?,?,?,1)
                        ON CONFLICT(qid,flag) DO UPDATE SET
                          sev=excluded.sev, detail=excluded.detail,
                          detected_at=excluded.detected_at, source=excluded.source, active=1""", flags)
    con.commit()
    con.close()
    print("已清关联图题:", len(records), " 挂留档标:", len(flags))


if __name__ == "__main__":
    main()
