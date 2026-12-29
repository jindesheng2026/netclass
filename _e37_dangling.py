# -*- coding: utf-8 -*-
"""D431：在池题里的断头图片残符（.png】/.wmf】 无 【IMG: 前缀）一律删除"""
import sqlite3, re, sys, json, os, time

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
IMG = re.compile(r"【IMG:[^】]*】")
DANGLING = re.compile(r"[^\s【\x00]{0,60}?\.(?:wmf|emf|png|jpe?g|gif|bmp)】")
BARE = re.compile(r"wmf】")


def _strip(seg):
    n = len(DANGLING.findall(seg)) + len(BARE.findall(seg))
    seg = DANGLING.sub("", seg)
    seg = BARE.sub("】", seg)
    return seg, n


def clean(v):
    if not v:
        return v, 0
    out, last, n = [], 0, 0
    for m in IMG.finditer(v):
        seg, c = _strip(v[last:m.start()])
        out.append(seg); out.append(m.group(0))
        n += c; last = m.end()
    seg, c = _strip(v[last:])
    out.append(seg); n += c
    if n == 0:
        return v, 0
    return "".join(out), n


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(DB); con.execute("PRAGMA busy_timeout=900000")
    rows = con.execute("select id, resource_id, stem, analysis, answer from questions where pickable=1").fetchall()
    print("扫描在池", len(rows))
    hit = []
    for qid, rid, s, a, ans in rows:
        s2, n1 = clean(s)
        a2, n2 = clean(a)
        ans2, n3 = clean(ans)
        if n1 or n2 or n3:
            hit.append((qid, rid, n1 + n2 + n3, s2, a2, ans2))
    print("断头残符题", len(hit), "｜残符总数", sum(x[2] for x in hit))
    for h in hit[:6]:
        print(h[0], h[1], h[2], "|", (h[3] or "")[:60].replace("\n", " "))
    fp = os.path.join(EXP, "断头残符_清理_%s.json" % time.strftime("%Y%m%d_%H%M%S"))
    json.dump([{"id": x[0], "rid": x[1], "n": x[2]} for x in hit], open(fp, "w", encoding="utf-8"), ensure_ascii=False)
    print("台账", fp)
    if apply:
        con.execute("create table if not exists _d431_bak (id integer primary key, stem text, analysis text, answer text)")
        bak = []
        for qid, rid, n, s2, a2, ans2 in hit:
            r = con.execute("select stem, analysis, answer from questions where id=?", (qid,)).fetchone()
            bak.append((qid,) + r)
        con.executemany("insert or replace into _d431_bak values (?,?,?,?)", bak)
        con.executemany("update questions set stem=?, analysis=?, answer=? where id=?",
                        [(s2, a2, ans2, qid) for qid, rid, n, s2, a2, ans2 in hit])
        con.commit(); print("已清理", len(hit))


if __name__ == "__main__":
    main()
