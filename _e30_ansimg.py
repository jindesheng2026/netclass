# -*- coding: utf-8 -*-
"""D424-B：answer 含【IMG:】的 2,457 题分流（纯图答案保留 / 水印图删 / 缺图按 D416 删引用）"""
import sqlite3, re, json, sys, os, hashlib, time

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
MEDIA = r"E:\jin\netclass\data\media"
RE_IMG = re.compile(r"【IMG:([^】]+)】")


def pngname(fn):
    return re.sub(r"\.(wmf|emf)$", ".png", fn, flags=re.I)


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(DB); con.execute("PRAGMA busy_timeout=900000")
    wm = json.load(open(os.path.join(EXP, "_e20_short_imgs.json"), encoding="utf-8"))
    wmmd5 = set()
    if isinstance(wm, dict):
        for v in wm.values():
            if isinstance(v, dict) and "md5" in v:
                sz = v.get("size") or [0, 0]
                if sz[1] == 36 and sz[0] in (324, 380):
                    wmmd5.add(v["md5"])
            elif isinstance(v, str):
                wmmd5.add(v)
    elif isinstance(wm, list):
        for v in wm:
            if isinstance(v, dict) and v.get("md5"):
                wmmd5.add(v["md5"])
    rows = con.execute("select id, resource_id, answer from questions where answer like '%【IMG:%'").fetchall()
    print("答案含图引用", len(rows), "｜水印指纹", len(wmmd5))
    keep_pure, keep_mix, miss_rm, wm_rm, empty_after = 0, 0, 0, 0, 0
    fix, dead, tap = [], [], []
    for qid, rid, ans in rows:
        refs = RE_IMG.findall(ans)
        d = os.path.join(MEDIA, str(rid))
        miss, wmhit = [], []
        for fn in refs:
            name = fn.strip()
            p1 = os.path.join(d, name)
            p2 = os.path.join(d, pngname(name))
            real = p1 if os.path.exists(p1) else (p2 if os.path.exists(p2) else None)
            if real is None:
                miss.append(name); continue
            try:
                md5 = hashlib.md5(open(real, "rb").read()).hexdigest()
            except Exception:
                md5 = ""
            if md5 and md5 in wmmd5:
                wmhit.append(name)
        text = RE_IMG.sub("", ans)
        has_text = bool(re.sub(r"[\s，。、；：,.;:()（）\-=]", "", text))
        if not miss and not wmhit:
            if has_text:
                keep_mix += 1
            else:
                keep_pure += 1
            continue
        new = ans
        for name in miss + wmhit:
            new = new.replace("【IMG:%s】" % name, "")
        new = re.sub(r"[ \t]{2,}", " ", new).strip()
        if not RE_IMG.findall(new) and not re.sub(r"[\s，。、；：,.;:()（）\-=]", "", new):
            empty_after += 1
            dead.append((qid, rid, ans, new))
        else:
            fix.append((qid, rid, ans, new))
        if miss:
            miss_rm += 1
        if wmhit:
            wm_rm += 1
    print("纯图答案保留", keep_pure, "｜图文混排保留", keep_mix)
    print("删失效引用", miss_rm, "｜删水印图", wm_rm, "｜删后无答案", empty_after)
    fp = os.path.join(EXP, "答案图引用分流_%s.json" % time.strftime("%Y%m%d_%H%M%S"))
    json.dump({"fix": fix, "dead": dead, "counts": [keep_pure, keep_mix, miss_rm, wm_rm, empty_after]},
              open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("台账", fp)
    if apply and (fix or dead):
        con.execute("create table if not exists _d424_ansimg_bak (id integer primary key, answer text, has_answer int)")
        bak = [(q, a, con.execute("select has_answer from questions where id=?", (q,)).fetchone()[0]) for q, r, a, n in fix + dead]
        con.executemany("insert or replace into _d424_ansimg_bak values (?,?,?)", bak)
        con.executemany("update questions set answer=? where id=?", [(n, q) for q, r, a, n in fix])
        con.executemany("update questions set answer='', has_answer=0, txt_bad=1, txt_reason='答案图失效(待补)' where id=?",
                        [(q,) for q, r, a, n in dead])
        con.commit(); print("已写 保留文本", len(fix), "｜清空", len(dead))


if __name__ == "__main__":
    main()
