# -*- coding: utf-8 -*-
import csv, collections, re
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\题干残缺靠答案图撑候选_20261216.csv",encoding="utf-8-sig")))
pict_kw=["如图","看图","阴影","连线","连一连","送信","列式","表示为","图中","下图","上图","示意","几何","电路","坐标","画图","数轴","统计图","图形"]
def is_pict(b): return any(k in b for k in pict_kw)
tight=[x for x in rows if not is_pict(x['正文']) and float(x['图KB'])>40]
print("宽口径",len(rows),"在池",sum(int(x['在池']) for x in rows))
print("收紧(无图示词+图>40KB)",len(tight),"在池",sum(int(x['在池']) for x in tight))
print("学科",dict(collections.Counter(x['学科'] for x in tight)))
for x in tight[:20]:
    print(x['题id'],x['学科'],x['图KB'],repr(x['正文']),"|",x['挂图'],"|",x['答案'])
with open(r"E:\jin\netclass\data\export\答案整段图挂题干_收紧候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(tight[0].keys())); w.writeheader(); w.writerows(tight)
