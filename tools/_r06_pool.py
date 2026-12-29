# -*- coding: utf-8 -*-
import sqlite3, json, re, os, time
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
IMG = re.compile(r"【IMG:([^】]+)】")
n1 = c.execute("select count(*) from questions where pickable=1 and stem like '%【IMG:%'").fetchone()[0]
tail = c.execute("select count(*) from questions where pickable=1 and stem like '%)】%' and stem like '%【IMG:%'").fetchone()[0]
print('池内带图题', n1, '题干以图结尾(粗略)', tail)
print('D240 处置名单', sum(1 for _ in open(r"E:\jin\netclass\data\export\题干带答案图_20261205.csv", encoding='utf-8-sig')) - 1)
print('_red3 条数', len(json.load(open(r"E:\jin\netclass\data\export\_red3.json", encoding='utf8'))) if os.path.exists(r"E:\jin\netclass\data\export\_red3.json") else 'na')
