# -*- coding: utf-8 -*-
"""D424-A：选项水印清除（精确站点名，不带任意前缀，避免吃掉正文）"""
import sqlite3, re, json, sys, os, time

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
LIST = os.path.join(EXP, "选项水印待核_20261215.json")

URL = re.compile(r"https?://[^\s，。；）)\]】]+")
WWW = re.compile(r"(?:www-[0-9a-z\-]+|[\[\(]?\s*www\.[%#&@\^~A-Za-z0-9\.\-]+[\]\)]?)")
BRK = re.compile(r"[\[\(][^\[\]\(\)]{0,30}(?:来源|中教网|教育出版网|zzste|z&ste)[^\[\]\(\)]{0,30}[\]\)]?")
SITE = re.compile(r"(?:21[·\s]?世纪\*?教育网版权所有|21[·\s]?世纪\*?教育网|21世纪教育网|21教育网|中小学教育网|中学资源网|学科网|菁优网|第一课件网|莲山课件)")
BRK2 = re.compile(r"[\[\(][^\[\]\(\)]{0,20}(?:教育网|学科网|菁优网|课件网)[\]\)]?")
TAILJUNK = re.compile(r"来?源[:：]?/?tiku/?$")
CODE = re.compile(r"2-1-c-n-j-y|21·cn·jy·com|c-n-j-y|21cnjy|zzste@p\.com|z&ste\^@p\.com|%#z&ste\^@p\.com|#\*~zzste@p?\^?\.?\^?com|\[来源:$")
TAILP = re.compile(r"[\s，、；;:：\-\[]+$")


def clean(t):
    s = URL.sub("", t)
    s = BRK.sub("", s)
    s = BRK2.sub("", s)
    s = TAILJUNK.sub("", s)
    s = WWW.sub("", s)
    s = SITE.sub("", s)
    s = CODE.sub("", s)
    s = re.sub(r"[ \t]{2,}", " ", s).strip()
    s = re.sub(r"来?源[:：]?\s*/?tiku/?", "", s).strip()
    s = TAILP.sub("", s)
    return s


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(DB); con.execute("PRAGMA busy_timeout=900000")
    items = json.load(open(LIST, encoding="utf-8"))
    changed, emptied, rejected = [], [], []
    for it in items:
        row = con.execute("select options, resource_id from questions where id=?", (it["id"],)).fetchone()
        if not row:
            rejected.append((it["id"], "gone")); continue
        try:
            arr = json.loads(row[0])
        except Exception:
            rejected.append((it["id"], "badjson")); continue
        new = [clean(t) if isinstance(t, str) else t for t in arr]
        if new == arr:
            rejected.append((it["id"], "no_change")); continue
        if len(new) != len(arr):
            rejected.append((it["id"], "count")); continue
        for a, b in zip(arr, new):
            if isinstance(a, str) and a.strip() and not b.strip():
                emptied.append((it["id"], row[1], a))
        changed.append((it["id"], row[1], row[0], json.dumps(new, ensure_ascii=False)))
    print("命中改写", len(changed), "｜选项被清空", len(emptied), "｜未改", len(rejected))
    fp = os.path.join(EXP, "选项水印清除台账_%s.json" % time.strftime("%Y%m%d_%H%M%S"))
    json.dump({"changed": changed, "emptied": emptied, "skip": rejected}, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for c in changed[:8]:
        o = json.loads(c[2]); n = json.loads(c[3])
        ch = [(a, b) for a, b in zip(o, n) if a != b]
        print("--", c[0], ch[0] if ch else "")
    print("台账", fp)
    if apply and changed:
        con.execute("create table if not exists _d424_opts_bak (id integer primary key, options text)")
        con.executemany("insert or replace into _d424_opts_bak values (?,?)", [(c[0], c[2]) for c in changed])
        con.executemany("update questions set options=? where id=?", [(c[3], c[0]) for c in changed])
        ids = sorted({e[0] for e in emptied})
        con.executemany("update questions set txt_bad=1, txt_reason='选项内容为水印(待补)' where id=?", [(i,) for i in ids])
        con.commit(); print("已写", len(changed), "｜标记纯水印选项题", len(ids))


if __name__ == "__main__":
    main()
