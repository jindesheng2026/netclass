# -*- coding: utf-8 -*-
import io, re
p = r"E:\jin\netclass\tools\pdf_rebuild.py"
s = io.open(p, encoding="utf-8").read()
old_start = s.index("def grow_band(")
old_end = s.index("def broken(")
new = '''def grow_band(bd, sp, near=14):
    """只向右吸收同行普通字符（公式右侧常混入非 SymbolMT 的数字/字母）"""
    by0 = min(s["bbox"][1] for s in bd); by1 = max(s["bbox"][3] for s in bd)
    x0 = min(s["bbox"][0] for s in bd); x1 = max(s["bbox"][2] for s in bd)
    others = sorted([s for s in sp if s not in bd
                     and not (s["bbox"][3] <= by0 + 1 or s["bbox"][1] >= by1 - 1)],
                    key=lambda z: z["bbox"][0])
    for _ in range(3):
        ext = [s for s in others if 0 <= s["bbox"][0] - x1 < near]
        if not ext: break
        x1 = max(s["bbox"][2] for s in ext)
        others = [s for s in others if s not in ext]
    return x0, x1, by0, by1

'''
s = s[:old_start] + new + s[old_end:]
io.open(p, "w", encoding="utf-8").write(s)
print("patched")
