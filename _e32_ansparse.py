# -*- coding: utf-8 -*-
"""D425：选择题/填空题 answer 字段装了「解析」——能抠出答案的抠出来，抠不出的一律出池"""
import sqlite3, re, sys, json, os, time

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
MARK = re.compile(r"【(?:分析|解析|详解|解答|点评|点睛|考点|专题|小题|标答)】")
HEADP = re.compile(r"^(?:分析|解答|解|点评|详解)[:：]?")
SEL = re.compile(r"故选[：:]?\s*([A-D])")
ANS1 = re.compile(r"故答案为[：:]?\s*(.{1,40})")
ANS2 = re.compile(r"答案为[：:]?\s*(.{1,40})")
ANS3 = re.compile(r"【答案】\s*(.{1,40})")
JUNK = re.compile(r"(如图|略|见解析|【IMG|（1）|(1)|①|②|…|\\.\\.\\.)")
BADWORD = re.compile(r"(分析|解析|详解|点评|解答过程|思路|点拨|考点|∵|∴|设|由题意)")

DEF = """qtype in ('choice','fill','judge') and (
 trim(answer) like '【分析】%' or trim(answer) like '【解析】%' or trim(answer) like '【详解】%'
 or trim(answer) like '【解答】%' or trim(answer) like '分析:%' or trim(answer) like '分析：%'
 or trim(answer) like '解答:%' or trim(answer) like '解答：%' or trim(answer) like '解：%'
 or trim(answer) like '点评:%' or trim(answer) like '点评：%'
 or answer like '%【分析】%' or answer like '%【详解】%' or answer like '%【解析】%')"""


def pick(ans, qtype):
    for rx in (ANS1, ANS2, ANS3):
        m = rx.search(ans)
        if m:
            v = m.group(1).strip()
            v = v.split("【")[0].split("故")[0].strip(" 。．，,")
            if v and len(v) <= 30 and not BADWORD.search(v) and not JUNK.search(v):
                if qtype == "choice":
                    if re.match(r"^[A-D]$", v):
                        return v, "取『答案』标记"
                    continue
                return v, "取『答案』标记"
    m = SEL.search(ans)
    if m and qtype == "choice":
        return m.group(1), "取『故选』"
    return None, "无可用答案标记"


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(DB); con.execute("PRAGMA busy_timeout=900000")
    rows = con.execute("select id, resource_id, qtype, answer, pickable, txt_reason from questions where " + DEF).fetchall()
    print("候选", len(rows))
    got, dump, keep = [], [], []
    for qid, rid, qt, ans, pk, tr in rows:
        if pk == 0 and (tr or "").startswith("解析段残块"):
            keep.append((qid, "已出池")); continue
        v, how = pick(ans, qt)
        if v:
            got.append((qid, rid, qt, ans[:60], v, how))
        else:
            dump.append((qid, rid, qt, ans[:60]))
    print("抠出答案", len(got), "｜扣不出→出池", len(dump), "｜已出池跳过", len(keep))
    for g in got[:6]:
        print("GOT", g[0], g[2], "|", g[4], "|", g[5])
    fp = os.path.join(EXP, "答案字段是解析_处置_%s.json" % time.strftime("%Y%m%d_%H%M%S"))
    json.dump({"got": got, "dump": dump, "skip": keep}, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("台账", fp)
    if apply:
        con.execute("create table if not exists _d425_ans_bak (id integer primary key, answer text, pickable int, txt_bad int, txt_reason text)")
        bak = []
        for qid, *rest in got:
            r = con.execute("select answer, pickable, txt_bad, txt_reason from questions where id=?", (qid,)).fetchone()
            bak.append((qid, r[0], r[1], r[2], r[3]))
        for qid, *rest in dump:
            r = con.execute("select answer, pickable, txt_bad, txt_reason from questions where id=?", (qid,)).fetchone()
            bak.append((qid, r[0], r[1], r[2], r[3]))
        con.executemany("insert or replace into _d425_ans_bak values (?,?,?,?,?)", bak)
        con.executemany("update questions set answer=?, txt_bad=0, txt_reason='' where id=?", [(v, qid) for qid, rid, qt, a, v, h in got])
        con.executemany("update questions set pickable=0, txt_bad=1, txt_reason='答案字段是解析(无法判分)' where id=?", [(qid,) for qid, rid, qt, a in dump])
        con.commit(); print("已抠答案", len(got), "｜已出池", len(dump))


if __name__ == "__main__":
    main()
