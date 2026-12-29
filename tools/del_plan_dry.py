# -*- coding: utf-8 -*-
"""删除 dry 终核：连库复判真坏三类，导出待删清单（不写库）。
1. r07_no_opt：options 空 + 答案 A-D + 尾括号 + 选择疑问词（选项在图里，救不回）。
2. r05_notice：题干整行答题卡须知，删行后题干为空（真题干丢失）。
3. r01_frag 双缺：公式碎片/炸行 且 答案空 且 解析空。
用法：--dry"""
import sqlite3, csv, os, re, glob, sys, datetime

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row

f = sorted(glob.glob(os.path.join(EXP, "allscan_block_*.csv")))[-1]
rows = list(csv.DictReader(open(f, encoding="utf-8-sig")))

R07_ONE = re.compile(r"^[ABCD]$")
R07_TAIL = re.compile(r"(（\s*）|\(\s*\)|（\s*　\s*）)\s*[．.。]?\s*$")
R07_SEL = re.compile(r"下列|以下|说法|正确|错误|属于|不属于|符合|不符合|可以是|可能是|是（|能（")
R07_IMG = re.compile(r"【IMG:[^】]*】")
R05_SENTS = [re.compile(p) for p in (
    u'^\s*\d?[．.、]?\s*答卷前.*$', u'^\s*\d?[．.、]?\s*答题前.*条形码.*$',
    u'^\s*\d?[．.、]?\s*答题前.*答题卡.*$', u'^.*回答第[Ⅰ1一]卷时.*涂黑.*$',
    u'^.*回答选择题时.*涂黑.*$', u'^.*答选择题时.*涂黑.*$', u'^.*选出每小题答案后.*涂黑.*$',
    u'^\s*非选择题.*作答.*$', u'^.*请在各题目的答题区域内作答.*$', u'^.*请按题号顺序.*答题区域.*$',
    u'^.*超出.{0,8}答题区.{0,8}(书写|作答)?的答案无效.*$', u'^\s*(密封线|装订线|此卷只装订).*$')]

plan = []  # qid, rid, reason, qtype, pk, stem, options, answer, analysis, images

for r in rows:
    d = con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,images,pickable FROM questions WHERE id=?",
                     (r["qid"],)).fetchone()
    if not d: continue
    qid, rid, qt, st, op, an, al, img, pk = d["id"], d["resource_id"], d["qtype"], d["stem"] or "", d["options"] or "", d["answer"] or "", d["analysis"] or "", d["images"] or "", d["pickable"]
    reason = None

    if "r07_no_opt" in r["flags"]:
        if op in ("", "[]", "{}") and R07_ONE.match((an or "").strip()):
            m = R07_TAIL.search(st.rstrip())
            if m:
                head = st[:m.start()]
                if len(re.sub(r"\s", "", R07_IMG.sub("", head))) >= 6 and R07_SEL.search(head):
                    reason = "r07_no_opt"
    elif "r05_notice" in r["flags"]:
        # 题干去掉须知行后是否为空
        lines = [l.strip() for l in st.split("\n") if l.strip()]
        core = []
        for l in lines:
            is_notice = any(p.match(l) and len(p.match(l).group(0)) >= len(l) * 0.85 for p in R05_SENTS)
            if not is_notice: core.append(l)
        if not core:
            reason = "r05_notice"
    elif "r01_frag" in r["flags"]:
        if not an.strip() and not al.strip():
            reason = "r01_frag_double_empty"

    if reason:
        plan.append((qid, rid, reason, qt, pk, st, op, an, al, img))

# 统计
import collections
stat = collections.Counter(x[2] for x in plan)
pool = sum(1 for x in plan if x[4] == 1)
print("待删总数", len(plan), "在池", pool)
for k, v in stat.items(): print("  ", k, v)
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
out = os.path.join(EXP, f"del_plan_{stamp}.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "reason", "qtype", "pickable", "stem", "options", "answer", "analysis", "images"])
    for x in plan:
        w.writerow([x[0], x[1], x[2], x[3], x[4], x[5][:200], x[6][:200], x[7][:80], x[8][:120], x[9]])
print("清单", out)
con.close()
