# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0, r"E:\jin\netclass")
import db
OUT = r"E:\jin\netclass\data\export\解析错误六题_修复_20261214.csv"
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["题号", "卷名", "卷ID", "题序", "病因", "处置"])
        rows = [
            (2084357, u"二阶行列式拍平：行列式上下两行拆成独立文本，c d 重复两遍，待求式掉到最后一行；answer 里也混着行列式标记", u"裁两张图（定义式 119×149 / 待求式 250×113），stem+解析共 3 处引用；answer 只留 −8；解析补 §分析/详解"),
            (2147843, u"题干被切掉九成（只剩 21 字），真题干整段落在 analysis 尾部，中间还夹页眉", u"题干搬回 stem，补 x^(3)/y^(3)/x^(2) 上标与 (2)(3) 小问；analysis 只留【分析】+【详解】"),
            (2147194, u"(−1/2025)^0 被拆成「−1」「0」「2025」三块；选项 D 塞了「【答案】B」红字截图；analysis 尾挂整段解析截图（与文字重复）", u"stem 改 (−1/2025)^(0)；选项 D 改 1/2025；删两张图"),
            (2114407, u"单选不唯一：B、C 两个选项都不成立（C 的 AB−BD = CB+CD ≠ CD）；配图还是第 5 题的（四条线段比长短）", u"出池 pickable=0"),
            (2145091, u"三个绝对值竖线都变成 ?；answer 里 ## 两侧是同一答案正反两种写法", u"stem 补 |m|/|n|/|m−n|；answer 改 -17或-23"),
            (1648137, u"丢了开头「【变式1-1】」和末尾填空；【点评】跑到【分析】前面", u"stem 补标签与 ______．；解析重排为【分析】→【解答】→【点评】"),
        ]
        for qid, why, how in rows:
            t = tuple(c.execute("select resource_id,seq,r.name from questions q join resources r on r.id=q.resource_id where q.id=?", (qid,)).fetchone())
            w.writerow([qid, t[2], t[0], t[1], why, how])
        w.writerow([])
        w.writerow(["同族A::行列式拍平", "36", "-", "-", "stem 含「规定符号」共 36 条，23 条无 IMG", "未批：有的是 f(x) 递推定义（正常），形态太杂"])
        w.writerow(["同族B::题干被切", "80", "-", "-", "stem<60 字且 analysis 含「阅读以上/解答下列问题/（第一步）」", "未批：与 §159 族 A 同源"])
        w.writerow(["同族D::选项塞解析", "12", "-", "-", "options 含 IMG 且含【答案】/【分析】/故选", "未批：每条形制不同，需逐个回原卷"])
        w.writerow(["同族E::竖线变 ?", "37", "-", "-", "stem 含「?，」", "未批：? 同时是 ∠/°/|/问号，一个符号多种病"])
        w.writerow(["同族F::answer 带 ##", "811", "-", "-", "两侧相同的仅 70 条，其余 741 条是同空多值", "不动：## 是多值分隔符，属正常"])
    print("台账 →", OUT)
