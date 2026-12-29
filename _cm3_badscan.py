# -*- coding: utf-8 -*-
import sqlite3, sys, re
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=180)
P = r"""SELECT count(*) FROM _cm3_add_bak_20261212 WHERE %s"""
print(u'补题总数:', c.execute(P % '1=1').fetchone()[0])
print(u'stem 以【解答/解析/分析/详解/答案】开头:', c.execute(
    P % "trim(stem) GLOB '【*' AND (stem LIKE '【解答】%' OR stem LIKE '【解析】%' OR stem LIKE '【分析】%' OR stem LIKE '【详解】%' OR stem LIKE '【答案】%' OR stem LIKE '【点评】%')").fetchone()[0])
print(u'stem 极短(<=15字):', c.execute(P % "length(replace(replace(stem,' ',''),char(10),''))<=15").fetchone()[0])
print(u'stem 含「故选」:', c.execute(P % "stem LIKE '%故选%'").fetchone()[0])
print(u'stem 无中文: ', c.execute(P % "stem NOT GLOB '*[一-龥]*'").fetchone()[0])
print(u'\n各卷伪题分布 top10（【解答】开头）:')
for x in c.execute("""SELECT resource_id,count(*) n FROM _cm3_add_bak_20261212
    WHERE stem LIKE '【解答】%' OR stem LIKE '【解析】%' OR stem LIKE '【分析】%' OR stem LIKE '【详解】%'
    GROUP BY resource_id ORDER BY n DESC LIMIT 10"""):
    print(u'  卷%s  %d 条' % x)
print(u'\n样本:')
for x in c.execute("""SELECT resource_id,seq,substr(stem,1,60) s,substr(answer,1,10) a FROM _cm3_add_bak_20261212
    WHERE stem LIKE '【解答】%' OR stem LIKE '【解析】%' OR stem LIKE '【分析】%' LIMIT 5"""):
    print(u'  卷%s seq%s | %s | ans=%s' % (x[0], x[1], x[2], x[3]))
