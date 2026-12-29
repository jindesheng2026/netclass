# -*- coding: utf-8 -*-
"""D420-1 题干页眉页脚清理：网址/站点名/页码标记/水印句
用法: python _e24_headfoot.py            # 预演，只打印
      python _e24_headfoot.py --apply    # 写库（先建备份表 _d420_head_bak）
"""
import sqlite3, re, sys, json, time

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"

URL = re.compile(r"(?:ht+ps?://|www\.)[A-Za-z0-9./\-_~:?=&%#]*", re.I)
DOM = re.compile(r"[0-9A-Za-z.\-·_]{0,10}(?:cnjy\.com|21cnjy\.com|5ykj\.com|zxxk\.com|jyeoo\.com|lspjy\.com|21-cn-jy\.com)", re.I)
NOISE = re.compile(r"(?:2-1-c-n-j-y|1-2-c-n-j-y|7-c-n-j-y|[0-9A-Za-z\-]{0,4}c-n-j-y)", re.I)
SITE = re.compile(r"[\u4e00-\u9fa5A-Za-z0-9·*]{0,8}?(?:21世纪教育网|教育网|资源网|学科网|菁优网|数学网|试题网|题库网|考试资料网|课件网|莲山课件|无忧考网|人教网|百度文库|道客巴巴|豆丁网)")
PAGE_ONLY = re.compile(r"^[—\-－]\s*\d+\s*[—\-－]$|^(?:试卷)?第\s*\d+\s*页[，,（(]?\s*共\s*\d+\s*页[）)]?$|^[（(]?\s*共\s*\d+\s*页[）)]?$|^第\s*\d+\s*页$")
SHOP = re.compile(r"淘宝店|微店|商铺|店铺|微信号|QQ\s*群|扫码|公众号")
DL = re.compile(r"(?:更多)?免费资源下载[^。\n]{0,40}")


def clean_line(line):
    """返回 None 表示整行丢弃；返回 (新文本, 是否有水印)"""
    t = line.strip()
    if PAGE_ONLY.match(t):
        return None, True
    has_wm = bool(URL.search(t) or SITE.search(t) or DOM.search(t) or NOISE.search(t))
    if not has_wm:
        return line, False
    if SHOP.search(t):
        return None, True
    s = t
    s = DL.sub("", s)
    # 是否水印在行尾（决定能否收尾去标点）
    tail_hit = bool(re.search(r"(?:ht+ps?://|www\.)[A-Za-z0-9./\-_~:?=&%#]*\s*$|(?:教育网|资源网|学科网|菁优网|数学网|试题网|题库网|莲山课件|课件)\s*$", t, re.I))
    s = DOM.sub("", s)
    s = NOISE.sub("", s)
    s = SITE.sub("", s)
    s = URL.sub("", s)
    s = re.sub(r"[|｜]\s*(?:视频|试卷|无需注册|无)\s*", "", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    if tail_hit:
        while True:
            t2 = re.sub(r"(?:[\s，,、；;：:－\-|｜_~*·]+|(?:21|2-1)[·\-]?(?:世纪)?[*·\-]?)$", "", s)
            if t2 == s:
                break
            s = t2
    if len(re.sub(r"\s", "", s)) <= 1 and s.strip() in ("", "网", "。"):
        return None, True
    return s, True


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(DB)
    con.execute("PRAGMA busy_timeout=900000")
    rows = con.execute("select id,stem from questions where stem like '%http%' or stem like '%www.%' or stem like '%资源网%' or stem like '%教育网%' or stem like '%学科网%' or stem like '%共%页%' or stem like '%第%页%' or stem like '%c-n-j-y%' or stem like '%cnjy%' or stem like '%shulihua%' or stem like '%bcjy%' or stem like '%speiyou%' or stem like '%zhikang%' or stem like '%Lspjy%' or stem like '%lspjy%' or stem like '%woxiaohui%'").fetchall()
    print("粗筛候选", len(rows))
    hits = []
    for qid, stem in rows:
        new, changed = [], False
        for ln in stem.split("\n"):
            r, ch = clean_line(ln)
            if r is None:
                changed = True
                continue
            if r != ln:
                changed = True
            new.append(r)
        if not changed:
            continue
        ns = "\n".join(new)
        ns = re.sub(r"[ \t]+\n", "\n", ns)
        ns = re.sub(r"\n{3,}", "\n\n", ns).strip()
        if ns != stem:
            hits.append((qid, stem, ns))
    print("实际改动", len(hits))
    for qid, o, n in hits[:10]:
        print("----", qid)
        print("  BEFORE", repr(o[-110:]))
        print("  AFTER ", repr(n[-110:]))
    res = [q for q, o, n in hits if URL.search(n) or SITE.search(n)]
    print("处理后仍含网址/站点名", len(res), res[:5])
    empt = [q for q, o, n in hits if not n.strip()]
    print("处理后题干为空", len(empt), empt[:5])
    json.dump([{"id": q, "old": o, "new": n} for q, o, n in hits],
              open(EXP + r"\题干页眉页脚台账_%s.json" % time.strftime("%Y%m%d_%H%M"), "w", encoding="utf-8"), ensure_ascii=False)
    if apply and hits:
        have = con.execute("select name from sqlite_master where type='table' and name='_d420_head_bak'").fetchone()
        if not have:
            con.execute("create table _d420_head_bak as select id, stem from questions where 0")
        con.executemany("insert into _d420_head_bak values (?,?)", [(q, o) for q, o, n in hits])
        con.executemany("update questions set stem=? where id=?", [(n, q) for q, o, n in hits])
        con.commit()
        print("已写库", len(hits))


if __name__ == "__main__":
    main()
