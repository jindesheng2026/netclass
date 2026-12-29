# -*- coding: utf-8 -*-
"""「如图悬空」分级清单：题干/答案提到图但全题无图标记

强依赖（不给图读不懂）：题干 12 字内出现「如图/如下图/见图」，或含「图中/图1/图甲/图①/图示/右图/左图」，
                      或作图类动词（画|作图|连一连|量一量|标出|观察|画出|画出图）。
弱依赖：句中顺带提一句「如图」，文字自足。
"""
import os, re, csv, sqlite3, collections
os.chdir(r"E:\jin\netclass")
IMG = re.compile(r"【IMG:[^】]*】")
WORD = re.compile(r"如图|如下图|见下图|如图所示|下图所示|见图|右图|左图")
HEADW = re.compile(r"^(?:如图|如下图|见图|观察图|看下图)")
MIDW = re.compile(r"图中|图1|图2|图甲|图乙|图①|图示|右图|左图|下图")
DRAW = re.compile(r"画一画|画出|画一个|画出图|作图|连一连|量一量|标出|观察|填一填|涂一涂")

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rs = {r["id"]: r for r in c.execute("SELECT id, name, subject, stage, grade FROM resources")}
rows = []
for q in c.execute("SELECT id, resource_id, seq, qtype, stem, answer, has_answer FROM questions "
                   "WHERE stem LIKE '%如图%' OR stem LIKE '%下图%' OR stem LIKE '%见图%' "
                   "OR answer LIKE '%如图%' OR answer LIKE '%下图%' OR answer LIKE '%见图%'"):
    s, a = q["stem"] or "", q["answer"] or ""
    if IMG.search(s + a) or not WORD.search(s + a):
        continue
    strong = bool(HEADW.search(s.strip()) or MIDW.search(s) or DRAW.search(s))
    r = rs.get(q["resource_id"])
    rows.append({"依赖": "强" if strong else "弱", "题id": q["id"], "卷id": q["resource_id"], "seq": q["seq"],
                 "题型": q["qtype"], "学科": r["subject"] if r else "", "年级": r["grade"] if r else "",
                 "有答案": "有" if (q["has_answer"] or (a or "").strip()) else "无",
                 "卷名": (r["name"] if r else "")[:54],
                 "题干": s.replace("\n", " ")[:110], "答案": a.replace("\n", " ")[:80]})

rows.sort(key=lambda x: (x["依赖"], x["卷id"], x["seq"]))
p = r"data\export\如图悬空_分级清单.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("合计 %d 题 / %d 卷" % (len(rows), len({x['卷id'] for x in rows})))
print("  强依赖 %d 题 / %d 卷" % (sum(1 for x in rows if x['依赖'] == '强'), len({x['卷id'] for x in rows if x['依赖'] == '强'})))
print("  弱依赖 %d 题 / %d 卷" % (sum(1 for x in rows if x['依赖'] == '弱'), len({x['卷id'] for x in rows if x['依赖'] == '弱'})))
by = collections.Counter((x['学科'], x['依赖']) for x in rows)
print("  学科分布(强):", [(k[0], v) for k, v in by.most_common() if k[1] == '强'][:8])
print("  强依赖里无答案 %d 题" % sum(1 for x in rows if x['依赖'] == '强' and x['有答案'] == '无'))
print("->", p)
print("\n【强依赖抽样 8】")
for x in [y for y in rows if y['依赖'] == '强'][:8]:
    print(" #%s 卷%s seq=%s [%s/%s]\n   题:%s" % (x['题id'], x['卷id'], x['seq'], x['学科'], x['年级'], x['题干'][:88]))
