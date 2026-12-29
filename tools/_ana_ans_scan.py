# -*- coding: utf-8 -*-
"""无答案题里「解析内嵌答案」抽取：先只扫描统计 + 抽样看形态，不写库
用法：python tools\_ana_ans_scan.py
"""
import os, re, sys, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")

MARK = re.compile(r"【\s*(答案|分析|详解|点睛|解答|解析|小问\d*|证明|点评)\s*】")
STOP = re.compile(r"【(答案|分析|详解|点睛|解答|解析|小问\d*|证明|点评)】")
LEAD = " \t\r\n：:　"

def clean(s):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s

def take_after(text, i):
    """从 i 之后取一段，遇到下一个【标记 或 连续两行 结束"""
    rest = text[i:]
    m = STOP.search(rest)
    if m:
        rest = rest[:m.start()]
    rest = rest.split("\n\n")[0]
    return rest

def extract(analysis, stem):
    a = (analysis or "").strip()
    if not a:
        return None
    # R1/R2：以【答案】或「答案：」开头
    m = re.match(r"^【\s*答案\s*】\s*", a)
    if m:
        seg = take_after(a, m.end())
        body = clean(seg)
        body = re.sub(r"^[：:]\s*", "", body)
        if body:
            return ("答案标记", body)
    m = re.match(r"^答案\s*[:：]\s*", a)
    if m:
        seg = take_after(a, m.end())
        body = clean(seg)
        if body:
            return ("答案冒号", body)
    # R3：故答案为：X
    m = re.search(r"故答案为\s*[:：]\s*", a)
    if m:
        seg = take_after(a, m.end())
        body = clean(seg)
        if body:
            return ("故答案为", body)
    # R4：故选：X / 故选X
    m = re.search(r"故选\s*[:：]?\s*([A-DＡ-Ｄ][A-DＡ-Ｄ、，,\s]*)", a)
    if m:
        letters = re.sub(r"[^A-DＡ-Ｄ]", "", m.group(1))
        if letters:
            return ("故选", letters)
    # R5：答案为：X（前面还有推导，取最后一次）
    ms = list(re.finditer(r"答案为\s*[:：]\s*", a))
    if ms:
        m = ms[-1]
        seg = take_after(a, m.end())
        body = clean(seg)
        if body:
            return ("答案为", body)
    return None

BAD_WORDS = ("解析", "分析", "详解", "如图", "本题", "由题意", "∵", "∵")

def ok_answer(body, stem):
    if not body or len(body) > 80:
        return False, "过长或空"
    if len(body.strip(" 。．.、，,；;")) == 0:
        return False, "无实义"
    for w in BAD_WORDS:
        if w in body:
            return False, "含解析词"
    s = re.sub(r"\s+", "", stem or "")
    b = re.sub(r"\s+", "", body)
    if s and b and (s[:30] == b[:30] or b[:20] in s):
        return False, "题干回抄"
    return True, ""

conn = sqlite3.connect(r"data/app.db", timeout=90)
conn.row_factory = sqlite3.Row
rows = conn.execute("""SELECT q.id, q.resource_id rid, q.seq, q.stem, q.analysis, r.subject
                       FROM questions q JOIN resources r ON r.id=q.resource_id
                       WHERE q.has_answer=0 AND q.analysis IS NOT NULL AND LENGTH(q.analysis)>=6""").fetchall()
print("无答案且有解析的题", len(rows))

stat = collections.Counter()
byrule_subj = collections.Counter()
samples = collections.defaultdict(list)
cand = []
for r in rows:
    got = extract(r["analysis"], r["stem"])
    if not got:
        stat["无信号"] += 1
        continue
    rule, body = got
    good, why = ok_answer(body, r["stem"])
    if not good:
        stat["弃:" + why] += 1
        continue
    stat["可抽"] += 1
    subj = r["subject"] or "(空)"
    byrule_subj[(rule, subj)] += 1
    cand.append({"qid": r["id"], "rid": r["rid"], "seq": r["seq"], "subject": subj,
                 "rule": rule, "answer": body})
    if len(samples[rule]) < 4:
        samples[rule].append((r["id"], subj, body[:70], (r["analysis"] or "")[:60].replace("\n", " ")))

print(dict(stat))
print("\n按规则×学科：")
for (rule, subj), n in byrule_subj.most_common(24):
    print("  %-8s %-6s %5d" % (rule, subj, n))
print("\n抽样：")
for rule, ss in samples.items():
    print(" [%s]" % rule)
    for s in ss:
        print("   题%-8s %-4s 抽到<%s>  解析开头<%s>" % s)

json.dump(cand, open(r"data\_ana_ans_cand.json", "w", encoding="utf-8"), ensure_ascii=False)
print("\n候选落盘 data\\_ana_ans_cand.json :", len(cand))
