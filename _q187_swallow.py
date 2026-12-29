# -*- coding: utf-8 -*-
"""§165 同族：解析尾部吞下一题/下一考点（知识点讲义 + 题号连排卷）
判据：analysis 内出现「\n考点N、」或「\nN．（20xx」/「\nN．（2x-2x」
安全线：截后 >= 120 字才动；不足 120 字只出清单
"""
import sys, re, json, argparse, csv, os
sys.path.insert(0, r"E:\jin\netclass")
import db

ap = argparse.ArgumentParser()
ap.add_argument("--apply", action="store_true")
a = ap.parse_args()

KP = re.compile(r"\n\s*考点\s*[一二三四五六七八九十0-9]{1,2}\s*[、：:]")
Z4 = re.compile(r"\n\s*\d{1,4}．\s*(（(?:19|20)\d{2}|（2\d-[2-3]\d)")
MIN_LEN = 120
OUT = r"E:\jin\netclass\data\export"

with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("select id, resource_id, analysis, stem, answer from questions where pickable=1 and length(analysis)>=120").fetchall()
    go = []
    skip = []
    for r in rows:
        t = tuple(r)
        an = t[2] or ""
        cands = [m for m in (KP.search(an), Z4.search(an)) if m]
        if not cands: continue
        best = min(cands, key=lambda m: m.start())
        if best.start() <= 20: continue
        new = an[:best.start()].rstrip()
        rec = dict(id=t[0], rid=t[1], old_len=len(an), new_len=len(new), pos=best.start(),
                   anchor=best.group(0).strip()[:22], tail=an[-40:].replace("\n", " "),
                   new_tail=new[-40:].replace("\n", " "))
        (go if len(new) >= MIN_LEN else skip).append(rec)

    print("可截(>=%d字): %d    缓冲(<%d字): %d" % (MIN_LEN, len(go), MIN_LEN, len(skip)))
    print("涉及卷:", len(set(x["rid"] for x in go)))

    c.execute("create table if not exists _q187anl2_bak as select * from questions where 0")
    for x in go + skip:
        c.execute("insert into _q187anl2_bak select * from questions where id=? and id not in (select id from _q187anl2_bak)", (x["id"],))
    print("bak:", c.execute("select count(*) from _q187anl2_bak").fetchone()[0])

    if a.apply:
        for x in go:
            r = c.execute("select analysis from questions where id=?", (x["id"],)).fetchone()
            an = r[0] or ""
            cands = [m for m in (KP.search(an), Z4.search(an)) if m]
            if not cands: continue
            best = min(cands, key=lambda m: m.start())
            c.execute("update questions set analysis=? where id=?", (an[:best.start()].rstrip(), x["id"]))
        c.commit()
        print("APPLIED 截断", len(go))
    else:
        print("DRY")

    # 出清单
    for name, lst in (("解析吞下一题_截断_20261214.csv", go), ("解析吞下一题_缓冲_短_20261214.csv", skip)):
        p = os.path.join(OUT, name)
        with open(p, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["题id", "卷id", "原解析长", "截后长", "截点位置", "锚点", "截后尾部"])
            for x in lst:
                w.writerow([x["id"], x["rid"], x["old_len"], x["new_len"], x["pos"], x["anchor"], x["new_tail"]])
        print("→", p, len(lst))
