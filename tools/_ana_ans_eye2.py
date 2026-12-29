# -*- coding: utf-8 -*-
"""抽检导出的明细（写库前）：从候选里随机看 15 条文字答案"""
import os, re, sys, json, random, sqlite3
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import importlib.util
spec = importlib.util.spec_from_file_location("run", r"tools\_ana_ans_run.py")
# 直接复用 extract 太绕，这里按同样规则手搓一遍仅用于抽样展示
IMGONLY = re.compile(r"^(【IMG:[^】]+】\s*)+$")
MARK = re.compile(r"【(答案|分析|详解|点睛|解答|解析|小问\d*|证明|点评)】")
BAD_WORDS = ("解析", "分析", "详解", "由题意", "∵", "证明",
             "根据", "如图", "题意", "画", "图", "设", "已知", "所以", "因此", "计算", "解：", "答：")
BAD_SEG = re.compile(r"[（(]\s*[2-9２-９二三四五六七八九]\s*[）)]")

conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
rows = conn.execute("""SELECT q.id, q.stem, q.analysis, q.options, r.subject FROM questions q
                       JOIN resources r ON r.id=q.resource_id
                       WHERE q.has_answer=0 AND q.answer IS NULL OR TRIM(COALESCE(q.answer,''))=''
                       """).fetchall()
def take_after(t, i):
    rest = t[i:]
    m = MARK.search(rest)
    if m: rest = rest[:m.start()]
    return rest.split("\n\n")[0]
cnt = 0
random.seed(3)
random.shuffle(rows)
for r in rows:
    if cnt >= 15: break
    a = (r["analysis"] or "").strip()
    m = re.search(r"故答案为\s*[:：]\s*", a)
    if not m: continue
    body = re.sub(r"\s+", " ", take_after(a, m.end())).strip().lstrip("。．.、，,；;：: 　")
    if not body or len(body) > 24 or IMGONLY.match(body): continue
    if any(w in body for w in BAD_WORDS) or BAD_SEG.search(body): continue
    cnt += 1
    print("题%-8s %-4s 抽<%s>" % (r["id"], r["subject"], body))
    print("      题干 %s" % (r["stem"] or "")[:64].replace("\n", " "))
