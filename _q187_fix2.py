# -*- coding: utf-8 -*-
"""§165 #1872964 题干混为题目：知识点段落混进题干
A 类：剥掉 stem 前缀（知识点段落），保留真题干
B 类：纯知识点段落，出池
"""
import sys, re, argparse
sys.path.insert(0, r"E:\jin\netclass")
import db

ap = argparse.ArgumentParser()
ap.add_argument("--apply", action="store_true")
a = ap.parse_args()

QNO = re.compile(r"\n?\s*(\d{1,4})[．.、]\s*(（\d{4}|【)[^）】]{0,40}[）】]")

# A 类：剥前缀
STRIP = [1702549, 1702555, 1703150, 1703155, 1703273, 1703315]

# 石拱桥题（#1703155/#1703315）答案与解析重建
GH_ANS = "（1）AD＝BD；（2）这座石拱桥主桥拱的半径约为19m．"
GH_ANL = (
    "【分析】（1）根据垂径定理便可得出结论；（2）设主桥拱半径为R，在Rt△OBD中，"
    "根据勾股定理列出R的方程便可求得结果．\n"
    "【解答】解：（1）∵OC⊥AB，∴AD＝BD；\n"
    "（2）设主桥拱半径为R，由题意可知AB＝26，CD＝5，\n"
    "∴BD＝1/2AB＝13，OD＝OC﹣CD＝R﹣5，\n"
    "∵∠ODB＝90°，∴OD^(2)+BD^(2)＝OB^(2)，\n"
    "∴(R﹣5)^(2)+13^(2)＝R^(2)，解得R＝19.4≈19，\n"
    "答：这座石拱桥主桥拱的半径约为19m．\n"
    "【点评】此题考查了垂径定理、勾股定理，解题的关键是方程思想的应用．"
)

# B 类：纯知识点段落，出池
OUT = [1318966, 1702548, 1702551, 1703146, 1703151, 1703153, 1703272,
       1703311, 1703313, 1673987, 1674584, 1675111, 1675113, 1872594,
       1872897, 1872964, 1872967, 2088451, 2089362]

with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    c.execute("create table if not exists _q187_bak as select * from questions where 0")
    c.execute("create table if not exists _q187_out_bak as select * from questions where 0")

    newstem = {}
    for qid in STRIP:
        r = c.execute("select stem from questions where id=?", (qid,)).fetchone()
        if not r:
            print("!! 缺题", qid); continue
        stem = r[0] or ""
        m = QNO.search(stem)
        if not m:
            print("!! 无锚", qid); continue
        newstem[qid] = stem[m.start():].strip()

    print("=" * 70)
    print("A 类剥前缀 %d 条" % len(newstem))
    for qid, s in newstem.items():
        print("#%-8s → %r" % (qid, s[:110]))

    for qid in STRIP:
        c.execute("insert into _q187_bak select * from questions where id=? and id not in (select id from _q187_bak)", (qid,))
    for qid in OUT:
        c.execute("insert into _q187_out_bak select * from questions where id=? and id not in (select id from _q187_out_bak)", (qid,))

    print("\nB 类出池 %d 条" % len(OUT))
    print("bak: strip=%d out=%d" % (
        c.execute("select count(*) from _q187_bak").fetchone()[0],
        c.execute("select count(*) from _q187_out_bak").fetchone()[0]))

    if a.apply:
        for qid, s in newstem.items():
            if qid in (1703155, 1703315):
                c.execute("update questions set stem=?, answer=?, analysis=? where id=?",
                          (s, GH_ANS, GH_ANL, qid))
            else:
                c.execute("update questions set stem=? where id=?", (s, qid))
        for qid in OUT:
            c.execute("update questions set pickable=0 where id=?", (qid,))
        c.commit()
        print("\nAPPLIED")
    else:
        print("\nDRY（未写库）")
