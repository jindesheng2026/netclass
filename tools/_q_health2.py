# -*- coding: utf-8 -*-
u"""体检二：无答案在池 / 答案不在选项 / 图文件缺失 / 题干过短样本"""
import sqlite3, json, os, re, sys, random
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row
MEDIA = r'E:\jin\netclass\data\media'
q = lambda s: c.execute(s).fetchone()[0]

print(u'在池但无答案 has_answer=0 :', q("SELECT count(*) FROM questions WHERE pickable=1 AND has_answer=0"))
print(u'在池、choice、答案非 ABCD :', q("SELECT count(*) FROM questions WHERE pickable=1 AND qtype='choice' AND has_answer=1 AND UPPER(TRIM(answer)) NOT IN ('A','B','C','D')"))
print(u'在池、choice、答案空      :', q("SELECT count(*) FROM questions WHERE pickable=1 AND qtype='choice' AND has_answer=1 AND TRIM(answer)=''"))
print(u'在池、choice、答案带点    :', q("SELECT count(*) FROM questions WHERE pickable=1 AND qtype='choice' AND has_answer=1 AND answer GLOB '[A-D]*' AND LENGTH(TRIM(answer))>2"))

print(u'\n--- 答案非 ABCD 样本 ---')
for r in c.execute("SELECT id,resource_id,qtype,answer FROM questions WHERE pickable=1 AND qtype='choice' AND has_answer=1 AND UPPER(TRIM(answer)) NOT IN ('A','B','C','D') LIMIT 8"):
    print(u'  #%s rid=%s ans=%r' % (r['id'], r['resource_id'], r['answer']))

print(u'\n--- 题干 <10 字样本 ---')
random.seed(3)
rows = c.execute("SELECT id,resource_id,qtype,stem FROM questions WHERE pickable=1 AND LENGTH(TRIM(stem))<10").fetchall()
print(u'  共 %d 条' % len(rows))
for r in random.sample(rows, min(10, len(rows))):
    print(u'  #%s rid=%s q=%s %r' % (r['id'], r['resource_id'], r['qtype'], (r['stem'] or '')[:60]))

print(u'\n--- 图文件缺失（抽样 300 条含图题）---')
IMG = re.compile(u'【IMG:([^】]+)】')
rows = c.execute("SELECT id,resource_id,stem FROM questions WHERE pickable=1 AND stem LIKE '%【IMG:%' ORDER BY id LIMIT 300").fetchall()
miss = tot = 0
bad = []
for r in rows:
    for fn in IMG.findall(r['stem']):
        tot += 1
        p = os.path.join(MEDIA, str(r['resource_id']), fn)
        if not os.path.exists(p):
            miss += 1; bad.append((r['id'], r['resource_id'], fn))
print(u'  引用 %d 张，缺失 %d 张' % (tot, miss))
for b in bad[:5]:
    print(u'   #%s rid=%s %s' % b)
