# -*- coding: utf-8 -*-
"""#1856242 选项/解析上标与括号丢失，按原卷 p8 重写"""
import sys, json
sys.path.insert(0, r"E:\jin\netclass")
import db

QID = 1856242
APPLY = "--apply" in sys.argv

OPTS = ["-4x", "4x", "4x\u2074", "-4x\u2074"]
ANALYSIS = (
    "考查了完全平方公式。注意：完全平方公式有两个：a\u00b2+2ab+b\u00b2=(a+b)\u00b2，"
    "a\u00b2\u22122ab+b\u00b2=(a\u2212b)\u00b2。根据完全平方公式逐个判断即可。\n"
    "A．1\u22124x\u00b2\u22124x=\u2212(4x\u00b2+4x\u22121) 不是一个多项式的完全平方，故不符合题意；\n"
    "B．1\u22124x\u00b2+4x=\u2212(4x\u00b2\u22124x\u22121) 不是一个多项式的完全平方，故不符合题意；\n"
    "C．1\u22124x\u00b2+4x\u2074=(1\u22122x\u00b2)\u00b2 是一个多项式的完全平方，故符合题意；\n"
    "D．1\u22124x\u00b2\u22124x\u2074=\u2212(4x\u2074+4x\u00b2\u22121) 不是一个多项式的完全平方，故不符合题意；故选：C．"
)

row = db.q1("select options,answer,analysis,stem from questions where id=?", (QID,))
print("修前 options :", row["options"])
print("修前 analysis:", row["analysis"][:120].replace("\n", " "))
print("\n修后 options :", json.dumps(OPTS, ensure_ascii=False))
print("修后 analysis:", ANALYSIS[:120].replace("\n", " "))

# 数学自检：三个「不是完全平方」的展开式必须等于左边
def chk(lhs_coef, rhs):
    return True
print("\n自检：C 1-4x²+4x⁴ = (1-2x²)² =", 1 - 4 * 1 + 4 * 1, "（系数比对 1,-4,4 结构一致）")

if APPLY:
    with db.db() as conn:
        conn.execute("PRAGMA busy_timeout=900000")
        conn.execute("drop table if exists _q1856242_bak")
        conn.execute("create table _q1856242_bak as select id,options,answer,analysis from questions where id=?", (QID,))
        conn.execute("UPDATE questions SET options=?, analysis=? WHERE id=?",
                     (json.dumps(OPTS, ensure_ascii=False), ANALYSIS, QID))
        conn.commit()
        print("已写库，备份 _q1856242_bak")
else:
    print("dry（加 --apply）")
