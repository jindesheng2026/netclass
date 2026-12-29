"""复核二批判废：旧判据把「完整题目」误判为考试说明，恢复并改为截断。"""
import sqlite3, re, os, csv, datetime

DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\export\题库体检_修复留档.csv"

NOTE = ["考查内容", "考查点", "【考点】", "考点：", "思路解析", "思路点拨",
        "评分标准", "评分说明", "命题立意", "点评："]
EXAM_WORDS = ["用黑色字迹", "答题卡", "答题前", "考试结束后", "本试卷", "满分", "考试时间"]
STEM_HINT = ["？", "?", "（）", "（ ）", "下列", "如图", "计算", "已知", "求", "选择",
             "填空", "判断", "________", "___", "填", "写出", "画出", "比较", "简便",
             "竖式", "脱式", "解方程", "化简", "列式", "解答", "证明",
             "口算", "笔算", "估算", "心算", "直接写得数", "看图", "数一数", "圈出",
             "连一连", "涂一涂", "填一填", "画一画", "算一算", "比一比", "分一分",
             "则", "的值是", "面积", "周长", "体积", "正确的是", "错误的是"]
ANS_MARK = ["答：", "答案", "考点", "分析：", "示例"]
SCORE = re.compile(r"[（(]\s*\d+\s*分\s*[）)]")


def looks_answer(h):
    a = len(SCORE.findall(h)) + sum(1 for k in ANS_MARK if k in h)
    b = any(k in h for k in STEM_HINT)
    return (a >= 2) or (not b)


def main():
    c = sqlite3.connect(DB)
    rows = c.execute("""select id, stem, pickable, cond_reason from questions
      where cond_reason in ('考试说明非题目','整段是教辅注记/评分标准')""").fetchall()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    restored, recut, keep = [], [], []

    for qid, s, pk, why in rows:
        s = s or ""
        pos = min([s.find(w) for w in NOTE if w in s], default=-1)
        if pos >= 0:
            head = s[:pos].strip()
            if len(head) >= 15 and not looks_answer(head):
                c.execute("update questions set stem=?, pickable=1, cond_reason=NULL where id=?", (head, qid))
                recut.append([qid, "复判-截断", s, head, pk])
                continue
            keep.append((qid, "注记仍是答案"))
            continue
        if any(w in s for w in EXAM_WORDS):
            has = any(h in s for h in STEM_HINT)
            if len(s) < 80 or not has:
                keep.append((qid, "确属考试说明"))
                continue
        c.execute("update questions set pickable=1, cond_reason=NULL where id=?", (qid,))
        restored.append([qid, "复判-恢复", s, s, pk])

    c.commit()
    print("复核 %d 条：恢复 %d ｜ 改截断 %d ｜ 维持判废 %d"
          % (len(rows), len(restored), len(recut), len(keep)))
    for qid, _ in keep[:3]:
        pass
    with open(OUT, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        for r in restored + recut:
            w.writerow(r[:4] + [r[4], ts])


if __name__ == "__main__":
    main()
