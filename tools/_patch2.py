# -*- coding: utf-8 -*-
import io
p = r"E:\jin\netclass\tools\pdf_rebuild.py"
s = io.open(p, encoding="utf-8").read()
a = s.index("def grow_band("); b = s.index("def broken(")
new = '''def _pure_math_text(t):
    t = (t or "").strip()
    if not t: return False
    if re.search(r"[\\u4e00-\\u9fff]", t): return False
    return bool(re.fullmatch(r"[0-9A-Za-z+\\-\\u2212\\u00d7\\u00f7=<>\\u2265\\u2264\\u2260\\u00b1\\u00b7.,;:()\\[\\]/{}\\u00a0 ]+", t))

def grow_band(bd, sp, near=14):
    """只向右吸收紧邻的纯数学字符（数字/字母/运算符），不吞中文正文"""
    by0 = min(s["bbox"][1] for s in bd); by1 = max(s["bbox"][3] for s in bd)
    x0 = min(s["bbox"][0] for s in bd); x1 = max(s["bbox"][2] for s in bd)
    others = sorted([s for s in sp if s not in bd
                     and _pure_math_text(s["text"])
                     and not (s["bbox"][3] <= by0 + 1 or s["bbox"][1] >= by1 - 1)],
                    key=lambda z: z["bbox"][0])
    for _ in range(3):
        ext = [s for s in others if 0 <= s["bbox"][0] - x1 < near]
        if not ext: break
        x1 = max(s["bbox"][2] for s in ext)
        others = [s for s in others if s not in ext]
    return x0, x1, by0, by1

'''
s = s[:a] + new + s[b:]
io.open(p, "w", encoding="utf-8").write(s)
print("patched")
