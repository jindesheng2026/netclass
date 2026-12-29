import os, sys, json, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
c.execute("PRAGMA journal_mode=WAL")
fixes = {}

fixes[1879392] = {
 "stem": ("下列不等式组：①{ x>-2，x<3 }；②{ x>0，x+2>4 }；③{ x+1>0，y-4<0 }；"
          "④{ x+3>0，x<-7 }；⑤{ x²+1<x，x²+2>4 }，其中是一元一次不等式组的个数（　）"),
 "analysis": ("本题考查一元一次不等式组的定义，根据共含有一个未知数、未知数的次数是 1 来判断．\n"
          "根据一元一次不等式组的定义判断即可．\n"
          "解：①{ x>-2，x<3 } 是一元一次不等式组；\n"
          "②{ x>0，x+2>4 } 是一元一次不等式组；\n"
          "③{ x+1>0，y-4<0 } 含有两个未知数，不是一元一次不等式组；\n"
          "④{ x+3>0，x<-7 } 是一元一次不等式组；\n"
          "⑤{ x²+1<x，x²+2>4 }，未知数是 2 次，不是一元一次不等式组，\n"
          "其中是一元一次不等式组的有 3 个，\n"
          "故选：B．"),
}

fixes[2089764] = {
 "stem": "已知 √102.01=10.1，若 √a=1.01，则 a=__________．",
 "analysis": ("【分析】本题考查了算术平方根的移动规律的应用，能根据移动规律填空是解此题的关键．根据算术平方根的移动规律，"
          "把被开方数的小数点每移动两位，结果移动一位，进行填空即可．\n"
          "【详解】解：∵√102.01=10.1，\n"
          "∴√1.0201=1.01，\n"
          "∵√a=1.01，\n"
          "∴a=1.0201；\n"
          "故答案为：1.0201．"),
}

fixes[1851762] = {
 "stem": ("观察下列单项式：x，−3x²，9x³，−27x⁴，81x⁵，−243x⁶，…考虑它们的系数和次数，"
          "请写出第 8 个：__________．"),
 "answer": "−3⁷x⁸（即 −2187x⁸）",
 "analysis": ("【分析】本题考查数字的变化类，根据题目中的单项式可以发现数字因数和字母的指数的变化特点，"
          "即可写出第 n 个单项式，即可得出结果．\n"
          "【详解】解：∵一列单项式：x，−3x²，9x³，−27x⁴，81x⁵，−243x⁶，…\n"
          "∴第 n 个单项式为 (−3)ⁿ⁻¹·n·xⁿ，\n"
          "当 n=8 时，这个单项式是 (−3)⁷×8×x⁸ = −3⁷x⁸，\n"
          "故答案为：−3⁷x⁸．"),
}

bak = []
for qid, kv in fixes.items():
    old = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    bak.append({"id": qid, "stem": old["stem"], "answer": old["answer"], "analysis": old["analysis"]})
    sets = ", ".join("%s=?" % k for k in kv)
    c.execute("UPDATE questions SET %s WHERE id=?" % sets, tuple(kv.values()) + (qid,))
    print("已改 #%s: %s" % (qid, ", ".join(kv.keys())))
c.commit()
p = r"data/backup/用户报3题_%s.json" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
json.dump(bak, open(p, "w", encoding="utf-8"), ensure_ascii=False)
print("备份:", p)
