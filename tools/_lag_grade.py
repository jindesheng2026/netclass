# -*- coding: utf-8 -*-
"""滞后题分档：哪些真能捞回"""
import sqlite3, json, re, sys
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
W = "from _lag_bak q join resources r on r.id=q.resource_id where " + base + " and (" + COND + ")"

RE_OPT = re.compile(r'^\s*(?:A\s*[.．、]|[A-D]\s*[.．、]\s*\S)')
RE_ANA = re.compile(r'(考点[:：]|故选|【解析】|解析[:：])')

rows = con.execute("select q.id, r.subject, q.stem, q.options, q.answer, q.analysis " + W).fetchall()
cat = {'opt_only':0, 'ana_stem':0, 'short':0, 'noans':0, 'ok':0}
by_subj = {}
ok_list = []
for r in rows:
    st = (r['stem'] or '').strip()
    ans = (r['answer'] or '').strip()
    ana = (r['analysis'] or '')
    if RE_OPT.match(st):
        k = 'opt_only'
    elif RE_ANA.search(st[:80]):
        k = 'ana_stem'
    elif len(st) < 8:
        k = 'short'
    elif not ans:
        k = 'noans'
    else:
        k = 'ok'
        ok_list.append(r['id'])
    cat[k] += 1
    by_subj.setdefault(r['subject'], {}).setdefault(k, 0)
    by_subj[r['subject']][k] += 1

tot = len(rows)
print("滞后题 %d 题\n" % tot)
names = {'opt_only':'题干只有选项（听力/选择碎片）','ana_stem':'题干是解析文本','short':'题干空壳(<8字)','noans':'题干正常但无答案','ok':'题干正常且有答案'}
for k in ('opt_only','ana_stem','short','noans','ok'):
    print("  %-28s %6d  %5.1f%%" % (names[k], cat[k], 100.0*cat[k]/tot))

print("\n--- 按学科 x 分档")
print("  %-6s %8s %8s %8s %8s %8s" % ('学科','只有选项','解析当题干','空壳','无答案','可捞回'))
for s in sorted(by_subj, key=lambda x: -sum(by_subj[x].values())):
    d = by_subj[s]
    print("  %-6s %8d %8d %8d %8d %8d" % (s, d.get('opt_only',0), d.get('ana_stem',0), d.get('short',0), d.get('noans',0), d.get('ok',0)))

print("\n--- 可捞回 %d 题，抽样 12 道" % len(ok_list))
if ok_list:
    qmarks = ','.join('?'*min(12, len(ok_list)))
    import random
    pick = random.sample(ok_list, min(12, len(ok_list)))
    for r in con.execute("select id, stem, options, answer from _lag_bak where id in (%s)" % ','.join('?'*len(pick)), pick):
        st = re.sub(r'\s+', ' ', re.sub(r'【[^】]{0,30}】', '', r['stem'] or ''))
        print("\n#%s" % r['id'])
        print("   ", st[:130])
        try:
            o = json.loads(r['options'] or '[]')
            print("   ", ' | '.join(str(x)[:28] for x in o[:4]))
        except: pass
        print("    答案:", (r['answer'] or '')[:40])
con.close()
