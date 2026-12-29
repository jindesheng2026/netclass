# -*- coding: utf-8 -*-
"""全库扫描：Symbol 字体误码残留（¹ £ ¥ ≠ 等）出现量与上下文"""
import os, re, sys, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
SYMS = {"¹": "≠?(0xB9)", "£": "≤?(0xA3)", "¥": "≥?(0xA5)", "³": "‴?(0xB3)", "²": "″?(0xB2)",
        "±": "±", "×": "×", "÷": "÷", "°": "°", "›": "›", "‹": "‹"}
stat = collections.Counter()
per_q = collections.Counter()
samples = collections.defaultdict(list)
for r in c.execute("""SELECT q.id, q.stem, q.answer, q.analysis, r.subject FROM questions q
                      JOIN resources r ON r.id=q.resource_id"""):
    txt = (r["stem"] or "") + "\n" + (r["answer"] or "") + "\n" + (r["analysis"] or "")
    for ch in SYMS:
        n = txt.count(ch)
        if n:
            stat[ch] += n
            per_q[ch] += 1
            if len(samples[ch]) < 8:
                i = txt.find(ch)
                samples[ch].append({"qid": r["id"], "subj": r["subject"], "ctx": txt[max(0, i - 25):i + 25].replace("\n", " ")})
print("字符出现量 / 涉及题数:")
for ch, n in stat.most_common():
    print("  %s (%s)  次数%-7s 题%-7s  学科前3: %s" % (ch, SYMS[ch], n, per_q[ch], ""))
print()
for ch in ("¹", "£", "¥", "³"):
    print("=== %s 样本 ===" % ch)
    for s in samples.get(ch, []):
        print("  题%s [%s] …%s…" % (s["qid"], s["subj"], s["ctx"]))
json.dump({k: v for k, v in samples.items()}, open(r"data\_sym_samples.json", "w", encoding="utf-8"), ensure_ascii=False)
print("\n落盘 data\\_sym_samples.json")
