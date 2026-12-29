import os, re, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
n = 0; tot = 0
for q in c.execute("SELECT id, stem FROM questions WHERE resource_id=736792"):
    tot += 1
    s = q["stem"] or ""
    # 分式丢分子：出现 "= ⏎x" / "= ⏎𝑥" / "= 图像" 或 "𝑦 =" 后紧跟换行
    if re.search(r"=\s*\n\s*[𝑥x]", s) or re.search(r"=\s*图像|=\s*图象", s) or re.search(r"=\s*的?图象", s):
        n += 1
print("卷 736792 共 %d 题，题干/答案里分式疑似丢分子 %d 题" % (tot, n))
