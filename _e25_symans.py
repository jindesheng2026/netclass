# -*- coding: utf-8 -*-
"""D420-2 答案只剩符号：清空 + has_answer=0（图即答案/运算符真答案不动）
用法: python _e25_symans.py [--apply]
"""
import sqlite3, re, sys, json, time

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
IMG = re.compile(r"【IMG:[^】]*】")
PUNC = re.compile(r"[\s\u3000（）()\[\]{}【】<>《》〈〉,，.。、;；:：!！?？\-—－_~·…\"'“”‘’/\\|＝=+*%#&@^$￥]")
OPCH = set("＜＞＝=≤≥≠<>√×✕÷+－-")


def core(a):
    return PUNC.sub("", IMG.sub("", a or ""))


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(DB)
    con.execute("PRAGMA busy_timeout=900000")
    rows = con.execute("select id,answer,has_answer,stem from questions").fetchall()
    img, op, junk = [], [], []
    for qid, a, ha, st in rows:
        if not (a or "").strip() or core(a) != "":
            continue
        st_img = IMG.sub("", a).strip()
        if "【IMG:" in (a or ""):
            img.append(qid)          # 图即答案，不动
            continue
        if st_img and set(re.sub(r"\s+", "", st_img)) <= OPCH:
            op.append((qid, a, ha))
            continue
        junk.append((qid, a, ha))
    print("答案去标点后为空 总计", len(img) + len(op) + len(junk))
    print("  含图(图即答案,不动)", len(img), " 运算符单符号(视为真答案,不动)", len(op), " 纯标点/占位(待清空)", len(junk))
    from collections import Counter
    print("  纯标点形态 top:", Counter(a.strip() for _, a, _ in junk).most_common(12))
    print("  运算符形态 top:", Counter(a.strip() for _, a, _ in op).most_common(8))
    print("  待清空中 has_answer=1:", sum(1 for _, _, h in junk if h == 1))
    json.dump({"junk": [[q, a, h] for q, a, h in junk], "op_keep": [[q, a, h] for q, a, h in op]},
              open(EXP + r"\答案只剩符号台账_%s.json" % time.strftime("%Y%m%d_%H%M"), "w", encoding="utf-8"), ensure_ascii=False)
    if apply and junk:
        con.execute("drop table if exists _d420_sym_bak")
        con.execute("create table _d420_sym_bak as select id, answer, has_answer from questions where 0")
        con.executemany("insert into _d420_sym_bak values (?,?,?)", [(q, a, h) for q, a, h in junk])
        con.executemany("update questions set answer='', has_answer=0 where id=?", [(q,) for q, a, h in junk])
        con.commit()
        print("已清空答案并置待补", len(junk))


if __name__ == "__main__":
    main()
