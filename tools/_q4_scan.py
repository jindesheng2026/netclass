import os, sys, re, json, sqlite3
os.chdir(r"E:\jin\netclass")
conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
rows = conn.execute("SELECT id, resource_id, stem, answer, analysis, pickable FROM questions").fetchall()
print("总数", len(rows))

A_brace = []   # 题干带 cases 花括号残渣
B_mix   = []   # 解析尾部混入后续题目
C_ans   = []   # 答案给了 (1)(2)(3) 但题干没有小问

CASE_CH = set("íìî")
TIP_RE  = re.compile(r"题型[一二三四五六七八九十]+[^\n]{0,20}\n")
NUM_RE  = re.compile(r"(?m)^\s*\d{1,2}\s*[．.、]")
PAREN_RE= re.compile(r"[(（]\s*\d\s*[)）]")

for q in rows:
    s = q["stem"] or ""
    a = q["analysis"] or ""
    ans = q["answer"] or ""
    # A: 题干 cases 残渣
    if sum(1 for ch in s if ch in CASE_CH) >= 2:
        A_brace.append(q["id"])
    # B: 解析里出现「题型X」标题（说明混入了后续章节）
    if TIP_RE.search(a):
        B_mix.append(q["id"])
    # C: 答案带小问编号，题干却没有
    if PAREN_RE.search(ans) and not PAREN_RE.search(s):
        C_ans.append(q["id"])

print("A 题干花括号残渣:", len(A_brace), "在池", sum(1 for i in A_brace if conn.execute("SELECT pickable FROM questions WHERE id=?", (i,)).fetchone()[0]))
print("B 解析混入后续题型:", len(B_mix))
print("C 答案小问题干无:", len(C_ans))
json.dump({"brace": A_brace, "mix": B_mix, "ansa": C_ans}, open(r"data/_q4_scan.json", "w", encoding="utf-8"))
# 抽样
for name, arr in (("A", A_brace), ("B", B_mix), ("C", C_ans)):
    print("---", name, "前 5 例:", arr[:5])
conn.close()
