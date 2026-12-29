# -*- coding: utf-8 -*-
"""滞后题质量抽样：题干/答案/图片文件是否在"""
import sqlite3, json, os, sys, re
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
NON = "('语文','英语','道法','生物','历史','地理','科学','')"
COND = pick_rules.cond('q', 'r.subject')
base = """coalesce(r.subject,'') in %s and q.pickable=0
  and coalesce(trim(r.subject),'')<>'' and coalesce(trim(r.dup_of),'')=''
  and coalesce(r.internal_only,0)=0 and coalesce(r.category,'')<>'教辅'
  and coalesce(trim(r.stage),'') in ('小学','初中')
  and not exists (select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)""" % NON
J = "from _lag_bak q join resources r on r.id=q.resource_id where "
W = J + base + " and (" + COND + ")"

# 答案空/非空 按学科
print("--- 答案空 vs 有 按学科")
for r in con.execute("""select r.subject,
   sum(case when coalesce(trim(q.answer),'')='' then 1 else 0 end) empty,
   sum(case when coalesce(trim(q.answer),'')<>'' then 1 else 0 end) has,
   sum(case when coalesce(trim(q.answer),'')='' and length(coalesce(q.analysis,''))>10 then 1 else 0 end) empty_but_ana
   """ + W + " group by r.subject order by empty desc"):
    print("   %-6s 答案空 %5d  有答案 %5d  其中解析有内容 %5d" % (r[0], r[1], r[2], r[3]))

# 图片文件存在性
MEDIA = r"E:\jin\netclass\data\media"
print("\n--- 带图题的图片文件是否在")
miss = 0; ok = 0; tot = 0
for r in con.execute("select q.id, q.resource_id, q.images " + W + " and q.images not in ('','[]')"):
    tot += 1
    try: fns = json.loads(r[2])
    except: fns = []
    bad = [f for f in fns if not os.path.exists(os.path.join(MEDIA, str(r[1]), f))]
    if bad: miss += 1
    else: ok += 1
print("   带图题 %d：图全在 %d，有缺图 %d" % (tot, ok, miss))

# 抽样
print("\n--- 抽样 16 道")
rows = con.execute("""select q.id, r.subject, r.stage, q.qtype, q.stem, q.options, q.answer, q.images
  """ + W + " order by random() limit 16").fetchall()
for r in rows:
    st = re.sub(r'\s+', ' ', re.sub(r'【[^】]{0,30}】', '', r['stem'] or ''))
    print("\n#%s [%s/%s/%s] 图:%s" % (r['id'], r['subject'], r['stage'], r['qtype'], r['images']))
    print("  题干:", st[:160])
    op = r['options']
    if op and op != '[]':
        try:
            o = json.loads(op)
            for x in o[:4]: print("   ", str(x)[:60])
        except: print("   选项(坏):", op[:80])
    print("  答案:", (r['answer'] or '(空)')[:60])
con.close()
