# -*- coding: utf-8 -*-
"""D505 六留档桶二次复判：现有 check_q 命中 + 新增强坏规则，只读 dry 统计。
不写库。输出各信号命中清单 CSV 供抽样核验干净率。
"""
import csv, sqlite3, re, json, os, sys, collections
sys.path.insert(0, r"E:\jin\netclass")
import qa

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
LEDGER = os.path.join(ROOT, "data", "export", "d505_eqvar_20261217_2004.csv")
OUT = os.path.join(ROOT, "data", "export", "d505_rejudge_dry.csv")

BINS = {"D", "F", "A2", "C", "B"}  # choice 27 并入对应桶
IMG = re.compile(r"【IMG[^】]*】")
HAN = re.compile(r"[一-鿿]")

def han(s): return len(HAN.findall(s or ""))
def alnum(s): return len(re.findall(r"[一-鿿A-Za-z0-9]", s or ""))

# 读台账候选（在池）
cand = {}
for r in csv.DictReader(open(LEDGER, encoding="utf-8-sig")):
    if r["pool"] != "1": continue
    for b in r["bucket"].split(";"):
        if b in BINS:
            cand.setdefault(int(r["qid"]), set()).add(b)
print("候选题", len(cand))

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
rows = []
qids = list(cand.keys())
for i in range(0, len(qids), 900):
    ch = qids[i:i+900]; ph = ",".join("?"*len(ch))
    cur = con.execute(f"""SELECT q.id,q.resource_id,q.qtype,q.seq,q.stem,q.options,q.answer,q.analysis,
        q.images,r.subject FROM questions q LEFT JOIN resources r ON q.resource_id=r.id
        WHERE q.id IN ({ph})""", ch)
    for r in cur:
        q = dict(r)
        q["_subject"] = r["subject"] or ""
        rows.append(q)
con.close()
print("库内读回", len(rows))

sig = collections.Counter()
hits = []
for q in rows:
    stem = q["stem"] or ""; opts_raw = q["options"] or ""
    ans = (q["answer"] or "").strip(); anl = (q["analysis"] or "").strip()
    plain = IMG.sub("", stem)
    try: opts = json.loads(opts_raw or "[]")
    except Exception: opts = []
    opts = [o for o in opts if isinstance(o, str)]
    opt_txt = " ".join(IMG.sub("", o) for o in opts)

    # 现有闸门
    res = qa.check_q(q)
    qa_flags = {x[0] for x in res}
    if res:
        sig["qa_hit"] += 1
        sig["qa:" + ",".join(sorted(qa_flags))] += 1

    # 新增强坏规则
    bad = []
    # R1 题干碎片残缺：汉字<5 且 无答案 且 无解析（judge/fill 也适用）
    if han(plain) < 5 and not ans and not anl and alnum(plain) < 8:
        bad.append("R1_stem_frag_noans")
    # R2 选项塌陷：choice 题选项 <2 或选项文字去符号后为空
    if q["qtype"] == "choice" and (len(opts) < 2 or alnum(opt_txt) < 4):
        bad.append("R2_opt_collapse")
    # R3 题干纯碎片：无完整中文句（汉字<4）且无答案（不论解析）
    if han(plain) < 4 and not ans:
        bad.append("R3_stem_bare")
    # R4 答案/解析吞题：analysis 为空但题干也无题干主体
    if not stem.strip():
        bad.append("R4_empty_stem")
    if bad:
        for b in bad: sig[b] += 1
        hits.append({"qid": q["id"], "rid": q["resource_id"], "qtype": q["qtype"],
                     "subject": q["_subject"], "bad": ";".join(bad),
                     "qa": ",".join(sorted(qa_flags)),
                     "stem": plain[:80], "answer": ans[:16], "opts": opts_raw[:50]})

print("信号分布:")
for k, v in sig.most_common(): print(" ", k, v)
print("强坏命中题", len(hits))
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(hits[0].keys()) if hits else ["qid"])
    w.writeheader(); w.writerows(hits)
print("台账", OUT)
