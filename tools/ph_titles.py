# -*- coding: utf-8 -*-
"""按源子目录汇总文件名里的「章节号+标题」，用于目录级教材版本判定。"""
import os, re, json, sys

SRC = r"E:\BaiduNetdiskDownload\初中整理266"
ROOTS = [
    ("八年级", "上册", r"八年级\八年级上册\八上物理"),
    ("八年级", "下册", r"八年级\八年级下册\八下物理"),
    ("九年级", "上册", r"九年级\九年级上册(1)\九上物理"),
    ("九年级", "下册", r"九年级\九年级下册(1)\九下物理"),
    ("九年级", "中考", r"九年级\中考专项\物理中考专项"),
]
CH = re.compile(r"^(?:第)?(\d{1,2})[\.\s、]?(\d{1,2})?\s*([^\s（(【」]{2,20})")
ZHANG = re.compile(r"^第(\d{1,2})章[\s\.．]*(.{2,20})")

out = []
for g, t, rel in ROOTS:
    base = os.path.join(SRC, rel)
    for dp, _, fs in os.walk(base):
        items = []
        for f in fs:
            if not f.lower().endswith((".pdf", ".docx", ".doc")):
                continue
            stem = os.path.splitext(f)[0]
            m = ZHANG.match(stem)
            if m:
                items.append("第%s章 %s" % (m.group(1), m.group(2).strip()))
                continue
            m = CH.match(stem)
            if m and m.group(2):
                items.append("%s.%s %s" % (m.group(1), m.group(2), m.group(3).strip()))
        if len(items) >= 3:
            uniq = sorted(set(items))
            out.append(dict(grade=g, term=t, dir=os.path.relpath(dp, base) if dp != base else ".",
                            n=len(items), titles=uniq))

with open(r"E:\jin\netclass\data\_ph_titles.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("子目录 %d 个带章节标题" % len(out))
for o in out:
    print("\n[%s-%s] %s  (%d)" % (o["grade"], o["term"], o["dir"][:60], o["n"]))
    print("   " + " | ".join(o["titles"][:10]))
