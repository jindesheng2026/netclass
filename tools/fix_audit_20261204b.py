"""体检二批：教辅注记截断 / 尾悬空括号 / 考试说明判废。
用法：python tools/fix_audit_20261204b.py [--apply]
"""
import sqlite3, re, csv, os, sys, datetime

ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
OUT = os.path.join(ROOT, "data", "export", "题库体检_修复留档.csv")

NOTE = ["考查内容", "考查点", "【考点】", "考点：", "思路解析", "思路点拨",
        "评分标准", "评分说明", "命题立意", "点评："]
EXAM_WORDS = ["用黑色字迹", "答题卡", "答题前", "考试结束后", "本试卷", "满分", "考试时间"]
# 题干特征词：中学 + 小学两类形态都要覆盖，否则小学口算/笔算卷会被误杀
STEM_HINT = ["？", "?", "（）", "（ ）", "下列", "如图", "计算", "已知", "求", "选择",
             "填空", "判断", "________", "___", "填", "写出", "画出", "比较", "简便",
             "竖式", "脱式", "解方程", "化简", "列式", "解答", "证明",
             "口算", "笔算", "估算", "心算", "直接写得数", "看图", "数一数", "圈出",
             "连一连", "涂一涂", "填一填", "画一画", "算一算", "比一比", "分一分",
             "则", "的值是", "面积", "周长", "体积", "正确的是", "错误的是"]
ANS_MARK = ["答：", "答案", "考点", "分析：", "示例"]
SCORE = re.compile(r"[（(]\s*\d+\s*分\s*[）)]")

APPLY = "--apply" in sys.argv


def looks_answer(h):
    a = len(SCORE.findall(h)) + sum(1 for k in ANS_MARK if k in h)
    b = sum(1 for k in STEM_HINT if k in h)
    return (a >= 2) or (b == 0)


def main():
    c = sqlite3.connect(DB)
    rows = c.execute("select id, stem, pickable from questions").fetchall()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cut, dead, tail = [], [], []

    for qid, s, pk in rows:
        if not s:
            continue
        pos = min([s.find(w) for w in NOTE if w in s], default=-1)
        if pos >= 0:
            head = s[:pos].strip()
            if len(head) >= 15 and not looks_answer(head):
                cut.append((qid, s, head, "教辅注记截断", pk))
            else:
                dead.append((qid, s, "整段是教辅注记/评分标准", pk))
            continue
        if any(w in s for w in EXAM_WORDS):
            # 长题干且带题干特征 → 是真题目（只是正文里提了「满分/答题卡」），不能判废
            has_hint = any(h in s for h in STEM_HINT)
            if len(s) < 80 or not has_hint:
                dead.append((qid, s, "考试说明非题目", pk))
                continue
        t = s.rstrip()
        if t.endswith(("（", "(")):
            n = t[:-1].rstrip()
            if len(n) >= 8:
                tail.append((qid, s, n, "尾悬空括号", pk))

        # 尾部悬空「（」不处理：分不清是被截断的「（）」还是子问题编号「（1）」，
        # 去掉后题干反而更断（「…可能是()或」→「…可能是()或」），留作已知缺陷
    print("教辅注记截断 %d ｜ 判废 %d ｜ 尾悬空括号(未处理) %d" % (len(cut), len(dead), len(tail)))
    for qid, old, new, why, pk in cut[:4]:
        print("  截断 #%s 尾…|%s|" % (qid, new[-60:].replace("\n", " / ")))
    for qid, old, why, pk in dead[:4]:
        print("  判废 #%s |%s|" % (qid, (old or "")[:60].replace("\n", " / ")))
    for qid, old, new, why, pk in tail[:4]:
        print("  尾括号 #%s 尾…|%s|" % (qid, new[-60:].replace("\n", " / ")))

    if not APPLY:
        print("\n[dry-run] 加 --apply 写库")
        return

    log = []
    for qid, old, new, why, pk in cut:
        c.execute("update questions set stem=? where id=?", (new, qid))
        log.append([qid, why, old, new, pk, ts])
    for qid, old, why, pk in dead:
        c.execute("update questions set pickable=0, cond_reason=? where id=?", (why, qid))
        log.append([qid, why, old, "", pk, ts])
    c.commit()
    with open(OUT, "a", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows(log)
    print("\n已写库 %d 条" % len(log))


if __name__ == "__main__":
    main()
