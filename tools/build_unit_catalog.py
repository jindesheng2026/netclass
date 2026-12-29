# -*- coding: utf-8 -*-
"""生成教材单元目录 data/unit_catalog.json —— 供智能组卷「单元卷」显示「第N章 章节名」。

单元名不靠臆造，全部取自题库里真实试卷名（如「第1章 有理数（测试卷）」），
按 (学科, 版本, 年级, 册次, 章号) 取出现最多的清洗后标题。
生成后可手工编辑该 JSON 修正个别名称。

  python tools/build_unit_catalog.py
"""
import os, re, sys, json, collections

ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT); os.chdir(ROOT)
import db

OUT = os.path.join(ROOT, "data", "unit_catalog.json")
BOOK = os.path.join(ROOT, "data", "textbook_toc.json")

GRADE = {"6": "六年级", "7": "七年级", "8": "八年级", "9": "九年级"}
TERM = {"s": "上", "x": "下"}

# 内置标准目录：题库统计不到的版本用它打底（题库统计到的会覆盖）
# 格式：学科|版本|年级|册次 → {章号: 章名}
STD = {
    "数学|人教版|七年级|上": {1: "有理数", 2: "整式的加减", 3: "一元一次方程", 4: "几何图形初步"},
    "数学|人教版|七年级|下": {5: "相交线与平行线", 6: "实数", 7: "平面直角坐标系", 8: "二元一次方程组",
                       9: "不等式与不等式组", 10: "数据的收集、整理与描述"},
    "数学|人教版|八年级|上": {11: "三角形", 12: "全等三角形", 13: "轴对称", 14: "整式的乘法与因式分解", 15: "分式"},
    "数学|人教版|八年级|下": {16: "二次根式", 17: "勾股定理", 18: "平行四边形", 19: "一次函数", 20: "数据的分析"},
    "数学|人教版|九年级|上": {21: "一元二次方程", 22: "二次函数", 23: "旋转", 24: "圆", 25: "概率初步"},
    "数学|人教版|九年级|下": {26: "反比例函数", 27: "相似", 28: "锐角三角函数", 29: "投影与视图"},

    "数学|北师大版|七年级|上": {1: "丰富的图形世界", 2: "有理数及其运算", 3: "整式及其加减",
                         4: "基本平面图形", 5: "一元一次方程", 6: "数据的收集与整理"},
    "数学|北师大版|七年级|下": {1: "整式的乘除", 2: "相交线与平行线", 3: "变量之间的关系",
                         4: "三角形", 5: "生活中的轴对称", 6: "概率初步"},
    "数学|北师大版|八年级|上": {1: "勾股定理", 2: "实数", 3: "位置与坐标", 4: "一次函数",
                         5: "二元一次方程组", 6: "数据的分析", 7: "平行线的证明"},
    "数学|北师大版|八年级|下": {1: "三角形的证明", 2: "一元一次不等式与一元一次不等式组", 3: "图形的平移与旋转",
                         4: "因式分解", 5: "分式与分式方程", 6: "平行四边形"},
    "数学|北师大版|九年级|上": {1: "特殊平行四边形", 2: "一元二次方程", 3: "概率的进一步认识",
                         4: "图形的相似", 5: "投影与视图", 6: "反比例函数"},
    "数学|北师大版|九年级|下": {1: "直角三角形的边角关系", 2: "二次函数", 3: "圆"},

    "物理|人教版|八年级|上": {1: "机械运动", 2: "声现象", 3: "物态变化", 4: "光现象",
                      5: "透镜及其应用", 6: "质量与密度"},
    "物理|人教版|八年级|下": {7: "力", 8: "运动和力", 9: "压强", 10: "浮力", 11: "功和机械能", 12: "简单机械"},
    "物理|人教版|九年级|上": {13: "内能", 14: "内能的利用", 15: "电流和电路", 16: "电压电阻",
                      17: "欧姆定律", 18: "电功率"},
    "物理|人教版|九年级|下": {19: "生活用电", 20: "电与磁", 21: "信息的传递", 22: "能源与可持续发展"},

    "物理|北师大版|八年级|上": {1: "物态变化", 2: "物质世界的尺度、质量和密度", 3: "物质的简单运动",
                        4: "声现象", 5: "光现象", 6: "常见的光学仪器", 7: "运动和力"},
    "物理|北师大版|八年级|下": {8: "压强与浮力", 9: "机械和功"},
    "物理|北师大版|九年级|上": {10: "机械能、内能及其转化", 11: "简单电路", 12: "欧姆定律",
                        13: "电功和电功率", 14: "磁现象", 15: "怎样传递信息"},
    "物理|北师大版|九年级|下": {16: "粒子和宇宙"},
}

CH = re.compile(r"第\s*(\d{1,2})\s*章\s*[：:·、\-\s]*([^（(【\[]+)")
UN = re.compile(r"第\s*(\d{1,2})\s*单元\s*[：:·、\-\s]*([^（(【\[]+)")
NOISE = re.compile(
    r"(单元测试试卷|单元测试题|单元测试|单元检测卷?|单元试卷及?参考答案?|单元达标|"
    r"章末检测[-—－]?|章末测试|章末|检测题|基础测试|综合测试|测试卷|测试题|"
    r"同步试题及?参考答案?|同步试题|试题及答案|试题|"
    r"同步练习|课时作业|复习卷|试卷|测试|检测|答案|参考答案|含答案|解析版|学生版|教师版)\s*$")
EXT = re.compile(r"\.(docx?|pdf|pptx?)$", re.I)
TAIL_NUM = re.compile(r"[\s\-_—]*\d+\s*$")
# 清洗后仍像「题型/节次」而不是章名的，判为不可用（宁可显示「第N章」，也不显示错名）
BAD_TITLE = re.compile(r"单元检测|单元测试|检测题|测试题|试卷|答案|复习|期中|期末|章节|"
                       r"第\s*[\d~～\-]+\s*节|课时|导学|练习册")


def clean(t):
    t = (t or "").strip()
    m = re.search(r"《([^》]{2,20})》", t)
    if m:
        return m.group(1).strip()
    t = re.split(r"[（(【\[]", t)[0]
    t = EXT.sub("", t)
    t = t.replace("　", " ").strip(" ·-—、:：")
    for _ in range(6):
        t2 = NOISE.sub("", t).strip(" ·-—、:：")
        if t2 == t:
            break
        t = t2
    t = TAIL_NUM.sub("", t).strip(" ·-—、:：")
    for tail in ("及", "和", "与", "同步", "全章", "单元", "章"):
        while t.endswith(tail) and len(t) > len(tail) + 1:
            t = t[:-len(tail)].strip(" ·-—、:：")
    if not t or re.fullmatch(r"[\d\s.\-]+", t):
        return ""
    if t in ("单元", "检测", "测试", "试卷", "答案"):
        return ""
    if len(t) > 18:
        t = t[:18]
    return t


def main():
    data = {}

    # 1) 电子教材目录（最高优先：章节名与编号都来自教材原件）
    book_filled = 0
    book_keys = set()          # 已由教材目录覆盖的 (学科|版本|年级|册)
    if os.path.exists(BOOK):
        toc = json.load(open(BOOK, encoding="utf-8"))
        for k, items in toc.items():
            try:
                ver, subj, tm = k.split("|")
                grade = GRADE[tm[0]]
                term = TERM[tm[1]]
            except Exception:
                continue
            book_keys.add("%s|%s|%s|%s" % (subj, ver, grade, term))
            for it in items:
                ch = it.get("ch") or 0
                if ch <= 0:
                    continue
                nm, kind = it.get("name"), it.get("kind", "章")
                if not nm:      # 兼容早期格式 {"title": "第1章 三角形的证明"}
                    m2 = re.match(r"^第\d+(章|单元)\s*(.+)$", it.get("title", ""))
                    if not m2:
                        continue
                    kind, nm = m2.group(1), m2.group(2).strip()
                data["%s|%s|%s|%s|%d" % (subj, ver, grade, term, ch)] = {
                    "title": nm, "kind": kind, "n": 0, "src": "book"}
                book_filled += 1

    # 2) 内置标准目录打底（仅教材目录未覆盖的册）
    for k, chs in STD.items():
        if k in book_keys:
            continue
        for ch, title in chs.items():
            data["%s|%d" % (k, ch)] = {"title": title, "kind": "章", "n": 0, "src": "std"}

    # 3) 题库统计兜底（教材目录/内置表都没有的册才用）
    book_sheets = set()        # 有教材目录的 (学科|版本|年级|册)：整册不接受题库章号，新旧教材编号会打架
    for k, v in data.items():
        if v.get("src") == "book":
            book_sheets.add(k.rsplit("|", 1)[0])
    rows = db.qall("select grade,subject,edition,book_term,chapter,name from resources "
                   "where chapter>0 and subject in ('数学','物理','化学')")
    cnt = collections.Counter()
    kind_of = {}
    for r in rows:
        m = CH.search(r["name"] or "")
        kind = "章"
        if not m:
            m = UN.search(r["name"] or "")
            kind = "单元"
            if not m:
                continue
        ch = int(m.group(1))
        title = clean(m.group(2))
        if not title:
            continue
        key = "%s|%s|%s|%s|%d" % (r["subject"], r["edition"] or "未标注",
                                  r["grade"] or "", r["book_term"] or "", ch)
        cnt[(key, title)] += 1
        kind_of[key] = kind
    best = {}
    for (k, t), n in cnt.items():
        if k not in best or (n, len(t)) > (best[k][1], len(best[k][0])):
            best[k] = (t, n)
    filled = 0
    for k, (t, n) in best.items():
        if BAD_TITLE.search(t):
            continue          # 脏标题不入目录，保留内置标准名或无名称
        if k.rsplit("|", 1)[0] in book_sheets:
            continue          # 该册已有教材目录，题库卷名的编号体系可能不同，不混入
        data[k] = {"title": t, "kind": kind_of.get(k, "章"), "n": n, "src": "lib"}
        filled += 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1, sort_keys=True)
    n_book = sum(1 for v in data.values() if v.get("src") == "book")
    print("单元目录 %d 条（教材 %d + 内置 %d + 题库 %d）→ %s"
          % (len(data), n_book, len(data) - n_book - filled, filled, OUT))
    st = collections.Counter((k.split("|")[0], k.split("|")[1]) for k in data)
    for k, v in st.most_common(30):
        print("  %-4s %-14s %d 条" % (k[0], k[1], v))


if __name__ == "__main__":
    main()

