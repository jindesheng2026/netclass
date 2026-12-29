# -*- coding: utf-8 -*-
import csv, os
OUT=r"E:\jin\netclass\data\export"
files={
 "D449回源台账":"_p07_回源台账_20261216.csv",
 "Ä新定义符号族":"_r93_Ä新定义符号候选_20261216.csv",
 "根式题干被求数丢失":"根式题干被求数丢失候选_20261216.csv",
 "根式答案分式散落":"根式答案分式散落候选_20261216.csv",
 "填空入空_尾部":"填空答案入空_尾部候选_20261216.csv",
 "填空入空_中段多空":"填空答案入空_中段多空候选_20261216.csv",
}
for k,fn in files.items():
    p=os.path.join(OUT,fn)
    if not os.path.exists(p): print(k,"缺文件"); continue
    with open(p,encoding="utf-8-sig") as f:
        rows=list(csv.DictReader(f))
    extra=""
    if k.startswith("D449") and rows:
        from collections import Counter
        col=[c for c in rows[0].keys()]
        # 找分档列
        for c in col:
            vals=Counter(str(r[c]) for r in rows)
            if len(vals)<=5: extra=f"  分档 {dict(vals)}"; break
    print(f"{k}: {len(rows)} 行{extra}")
