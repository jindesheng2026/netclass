# -*- coding: utf-8 -*-
import csv, re, random
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D25\D25_分层.csv',encoding='utf-8-sig')))
PAGE=re.compile(r'分层练习|解析版|学生版|教师版|^\s*页\s|【知识点】|【点睛】|【分析】|【点评】|【详解】|不唯一|分别代入|验证即可|代入关系式')
FRAG=re.compile(r'[（(]\d[）)]\s*[²³]?\s*(?:\n|$|或|．|\.)|[³²]\s*$')
clean=[r for r in rows if r['cat']=='LONG_在位候选' and not PAGE.search(r['ans']) and not FRAG.search(r['ans'])]
random.seed(11)
for r in random.sample(clean,20):
    print(f"#{r['qid']} {r['qt']} ha={r['ha']} al={r['ans_len']}")
    print("  S:",r['stem'])
    print("  A:",r['ans'])
