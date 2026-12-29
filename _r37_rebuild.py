# -*- coding: utf-8 -*-
import sqlite3, os, re
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
qid = 1953306
stem, ana = c.execute("SELECT stem,analysis FROM questions WHERE id=?", (qid,)).fetchone()

def rebuild_stem(s):
    lines = s.split("\n")
    out = []
    i = 0
    while i < len(lines):
        up = lines[i].strip()
        if i+2 < len(lines):
            mid, dn = lines[i+1].strip(), lines[i+2].strip()
            if up == "650 400" and dn == "2x -3 x" and "解法一" in mid:
                out.append("解法一：所列出的方程为 (650)/(2x-3) = (400)/(x) ；")
                i += 3; continue
            if up == "650 400" and dn == "x x" and "解法二" in mid:
                out.append("解法二：所列出的方程为 (650)/(x) = 2×(400)/(x) - 3 ．")
                i += 3; continue
        out.append(lines[i]); i += 1
    return "\n".join(out)

def rebuild_ana(s):
    lines = s.split("\n")
    out = []
    i = 0
    while i < len(lines):
        up = lines[i].strip()
        if i+2 < len(lines):
            mid, dn = lines[i+1].strip(), lines[i+2].strip()
            if up == "650 400" and dn == "2x -3 x" and mid.startswith("="):
                out.append("(650)/(2x-3) = (400)/(x) ，")
                i += 3; continue
            if up == "650 400" and dn == "x x" and mid.startswith("="):
                out.append("(650)/(x) = 2×(400)/(x) - 3 ，")
                i += 3; continue
        out.append(lines[i]); i += 1
    # 去末尾空行/页脚残行
    while out and out[-1].strip() in ("", "页"):
        out.pop()
    return "\n".join(out)

new_stem = rebuild_stem(stem)
new_ana = rebuild_ana(ana)

print("===== STEM 旧 =====")
print(stem)
print("\n===== STEM 新 =====")
print(new_stem)
print("\n===== ANALYSIS 旧 =====")
print(ana)
print("\n===== ANALYSIS 新 =====")
print(new_ana)

# 校验新文本不再含三行碎片
for name, t in (("stem", new_stem), ("ana", new_ana)):
    assert "2x -3 x" not in t and "\nx x" not in t.replace("(x)",""), name+" 残留"
print("\n校验通过：三行碎片已清除")
c.close()
