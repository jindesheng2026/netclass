# -*- coding: utf-8 -*-
"""第1步：根号丢失题出池（保守档，已抽样目视 26 条 → 真坏 25 条 96%）

保守档判据（全部满足）：
  - 数学、在池、题干无 √
  - 题干含「在实数范围内有意义 / 实数范围内有意义 / 二次根式 / 根号」
  - options 无 √ 且无 IMG（选项是文本，不是图）
  - images 为空（题面没有任何图兜底）
  - 汉字数 ≤ 50
  - 排除纯求值句「N 的算术平方根/平方根/立方根」、概念题（被开方数/小数点/课标条目）、
    「保留根号/最简/同类二次根式」、「下列各式」(无「有意义」)
用法： --dry（只出台账） / --apply（出池 + 备份 + 打 flag）
"""
import sqlite3, csv, re, argparse, os

DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\export\根号丢失出池_保守档_20261212.csv"
BAK = "_sqrt_lost_out_bak"

EX1 = re.compile(r"^\W*\d+\s*的\s*(算术平方根|平方根|立方根|n\s*次方根)")
EX2 = re.compile(r"被开方数|小数点|【知识点】|【考点】|了解|掌握|理解|课程标准")


def cn(s):
    return len(re.sub(r"[^\u4e00-\u9fa5]", "", s or ""))


def build(c):
    rows = c.execute("""
        select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.images,r.name
        from questions q join resources r on r.id=q.resource_id
        where r.subject='数学' and q.pickable=1 and instr(q.stem,'√')=0
          and (instr(q.stem,'在实数范围内有意义')>0 or instr(q.stem,'实数范围内有意义')>0
               or instr(q.stem,'二次根式')>0 or instr(q.stem,'根号')>0)
    """).fetchall()
    out = []
    for qid, rid, seq, qt, stem, opt, imgs, vol in rows:
        o = opt or ""
        im = imgs or ""
        s = stem or ""
        if "√" in o or "IMG" in o:
            continue
        if im not in ("", "[]"):
            continue
        if cn(s) > 50:
            continue
        if EX1.search(s.strip()) or EX2.search(s):
            continue
        if "保留根号" in s or "最简二次根式" in s or "同类二次根式" in s:
            continue
        if "下列各式" in s and "有意义" not in s:
            continue
        out.append(dict(qid=qid, rid=rid, seq=seq, qtype=qt, pickable=1,
                        hit="根式语境+无√+无图兜底",
                        stem=s[:200].replace("\n", "\\n"), vol=(vol or "")[:60]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=180)
    c.row_factory = sqlite3.Row
    out = build(c)
    print("保守档候选:", len(out), "卷:", len({x['rid'] for x in out}))
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()) if out else ["qid"])
        w.writeheader()
        w.writerows(out)
    print("台账:", OUT)

    if not a.apply:
        return
    before = c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    c.execute("drop table if exists %s" % BAK)
    c.execute("""create table %s(qid integer primary key, rid integer, seq integer,
                 pickable_old integer, stem text, options text, images text, tag text)""" % BAK)
    c.executemany("""insert into %s(qid,rid,seq,pickable_old,stem,options,images,tag)
        select id,resource_id,seq,pickable,stem,options,images,'sqrt_lost' from questions where id=?""" % BAK,
                  [(x["qid"],) for x in out])
    c.executemany("update questions set pickable=0 where id=?", [(x["qid"],) for x in out])
    for x in out:
        c.execute("""insert or replace into quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
            values(?,?,?,?,?,datetime('now','localtime'),?,1)""",
                  (x["qid"], x["rid"], "formula_lost", 1,
                   "题干缺根号（根式语境但无√且无图兜底）", "sqrt_out"))
    c.commit()
    after = c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    print("apply 完成：出池 %d 条，池 %d → %d，备份表 %s" % (len(out), before, after, BAK))


if __name__ == "__main__":
    main()
