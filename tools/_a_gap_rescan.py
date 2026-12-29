import os, sys, re, json, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = c.execute("SELECT id, resource_id, answer, analysis, pickable FROM questions WHERE answer IS NOT NULL AND answer<>''").fetchall()
print("有答案题", len(rows))

P = re.compile(r"[（(]\s*(\d{1,2})\s*[)）]")
BADPREV = set("/√^−-+×÷.")

def real_gaps(ans):
    """返回真空小问号列表：编号前一个非空白字符不能是运算/根号符号"""
    out = []
    for m in P.finditer(ans):
        i = m.start()
        # 往前找第一个非空白字符
        j = i - 1
        while j >= 0 and ans[j] in " \t\u3000":
            j -= 1
        prev = ans[j] if j >= 0 else "\n"
        if prev in BADPREV:
            continue
        if prev == "/" or prev == "√":
            continue
        # 编号后必须紧跟空白或行尾/换行（像「（2） 空」）
        tail = ans[m.end():m.end()+6]
        if not (tail == "" or tail[0] in " \t\u3000\n；;，,、"):
            continue
        # 判断该编号后是否为空
        seg = tail.strip()
        if seg == "" or seg[0] in "（(" and P.match(ans, m.end()+ (len(tail)-len(tail.lstrip(" \t\u3000")))):
            out.append(m.group(1))
    return out

A2 = []
for q in rows:
    g = real_gaps(q["answer"] or "")
    if g and (q["analysis"] or "").strip() and len((q["analysis"] or "").strip()) >= 40:
        A2.append(q["id"])
print("A 类重扫（收紧判据）:", len(A2), "在池", sum(1 for i in A2 if c.execute("SELECT pickable FROM questions WHERE id=?", (i,)).fetchone()[0]))
old = set(x["id"] for x in json.load(open(r"data\_ans_gap_A.json", encoding="utf-8")))
print("旧 9,440 中被判为误判（应放回）:", len(old - set(A2)))
print("新判据新增（旧没有的）:", len(set(A2) - old))
json.dump(A2, open(r"data\_ans_gap_A2.json", "w", encoding="utf-8"))
c.close()
