# -*- coding: utf-8 -*-
"""D430：在池收尾——题干含『故选』/答案含解析标记的出池；stem/analysis 里 wmf/emf 引用归一为 png"""
import sqlite3, re, os, sys, json, time

DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
EXP = r"E:\jin\netclass\data\export"
IMG = re.compile(r"【IMG:(.+?)】")


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(DB); con.execute("PRAGMA busy_timeout=900000")
    bad = con.execute("""select id, resource_id, txt_reason, substr(stem,1,60) from questions
                         where pickable=1 and (stem like '%故选%'
                           or (qtype in ('choice','fill','judge') and (answer like '%【分析】%'
                               or answer like '%【解析】%' or answer like '%【详解】%' or answer like '%【解答】%')))""").fetchall()
    print("在池缺陷题（题干含故选/答案含解析标记）", len(bad))

    conv, miss = [], 0
    for qid, rid, stem, ana in con.execute("""select id, resource_id, stem, analysis from questions
                                              where pickable=1 and (stem like '%.wmf%' or stem like '%.emf%'
                                                 or analysis like '%.wmf%' or analysis like '%.emf%')"""):
        new_s = new_a = None
        for field, val in (("s", stem or ""), ("a", ana or "")):
            if ".wmf" not in val and ".emf" not in val:
                continue
            def fix(m):
                fn = m.group(1)
                if fn.lower().endswith((".wmf", ".emf")):
                    png = fn.rsplit(".", 1)[0] + ".png"
                    if os.path.exists(os.path.join(MEDIA, str(rid), os.path.basename(png))):
                        return "【IMG:%s】" % png
                    return m.group(0)
                return m.group(0)
            v2 = IMG.sub(fix, val)
            if v2 != val:
                if field == "s":
                    new_s = v2
                else:
                    new_a = v2
        if new_s or new_a:
            conv.append((qid, rid, bool(new_s), bool(new_a)))
            if apply:
                con.execute("update questions set stem=?, analysis=? where id=?",
                            (new_s if new_s else stem, new_a if new_a else ana, qid))
    print("wmf/emf 可归一为 png 的题", len(conv))
    fp = os.path.join(EXP, "在池收尾_%s.json" % time.strftime("%Y%m%d_%H%M%S"))
    json.dump({"bad": bad, "conv": conv}, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("台账", fp)
    if apply:
        con.execute("create table if not exists _d430_bak (id integer primary key, pickable int, stem text, analysis text)")
        ids = [x[0] for x in bad] + [x[0] for x in conv]
        bak = []
        for qid in set(ids):
            r = con.execute("select pickable, stem, analysis from questions where id=?", (qid,)).fetchone()
            bak.append((qid,) + r)
        con.executemany("insert or replace into _d430_bak values (?,?,?,?)", bak)
        con.executemany("""update questions set pickable=0, txt_bad=1,
                           txt_reason='题干混入解析/答案（在池收尾出池）' where id=?""",
                        [(x[0],) for x in bad])
        con.commit()
        print("已出池", len(bad), "｜已归一图片引用", len(conv))
        print("复查 在池 wmf/emf:", con.execute("select count(*) from questions where pickable=1 and (stem like '%.wmf%' or analysis like '%.wmf%')").fetchone()[0])


if __name__ == "__main__":
    main()
