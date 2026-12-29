# -*- coding: utf-8 -*-
import csv, os, collections
os.chdir(r"E:\jin\netclass\data\export")
rows=list(csv.DictReader(open("讲义段落混入题干候选_20261216.csv",encoding="utf-8-sig")))
tight=[r for r in rows if r['body_hit']=='1']
out=[r for r in rows if r['body_hit']=='0']
print("收紧",len(tight),"在池",sum(int(r['inpool']) for r in tight))
print("误伤(首行卷标题)",len(out))
print("收紧 学科",dict(collections.Counter(r['subject'] for r in tight)))
print("收紧 题型",dict(collections.Counter(r['qtype'] for r in tight)))
print("收紧 子类: 类型标题",sum(int(r['type_title']) for r in tight),
      "方法总结",sum(int(r['method_summary']) for r in tight),
      "解题技巧",sum(int(r['tips']) for r in tight))
print("在池学科",dict(collections.Counter(r['subject'] for r in tight if r['inpool']=='1')))
# 本卷两题 rid
print("rid25037 在台账:",[r['id'] for r in rows if r['rid']=='25037'])
print("rid25045 在台账:",[r['id'] for r in rows if r['rid']=='25045'])
