# -*- coding: utf-8 -*-
r"""fix_rest.py —— 收尾清理残留 AUTO_FIX + BLOCK

修正上一版 fix_all.py 的两个缺陷：
  1. 页眉/水印/推广各自基于原始 stem 清洗，互相覆盖 → 本版累积清洗一次写回
  2. D305/D312/D313 只置 has_answer=0，answer 未清，检测仍报 → 本版清 answer
D118（度符号 o）不处理。
默认 dry-run，--apply 写库。
"""
import sqlite3, json, re, os, sys, csv

DB = r'E:\jin\netclass\data\app.db'
CSV_IN = r'E:\jin\netclass\data\export\规则全量检测_20261205.csv'
APPLY = '--apply' in sys.argv

RE_IMG = re.compile(r'【(?:IMG|FIG):([^】]+)】')
RE_PAGE = re.compile(r'(第\s*\d+\s*页|共\s*\d+\s*页)')
RE_WM = re.compile(r'(组卷网|学科网|菁优网|版权所有|著作权|淘宝店|喜子的商铺|声明：)')
RE_AD = re.compile(r'(微信公众号|扫码关注|加微信|微信号|QQ群|乐心教育|邦德教育|升学无忧|关注我们|免费领取)')

# D501 的卷 id 从检测清单里取
d501_rid = set()
try:
    with open(CSV_IN, encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            if row['编号'] == 'D501' and row['样例']:
                for m in re.finditer(r'卷(\d+)', row['样例']):
                    d501_rid.add(int(m.group(1)))
except Exception as e:
    print('读清单失败:', e)

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
blocked = {r[0] for r in c.execute('select rid from pool_block where coalesce(active,1)=1')}
fail_ids = {x[0] for x in c.execute("select id from resources where parse_status='failed'")}

upd_stem, upd_ana, clear_ans = [], [], set()
out_ids, out_rid = set(), set()
hit = {'D108': 0, 'D110': 0, 'D120': 0, 'D405': 0, 'D305': 0, 'D312': 0, 'D313': 0, 'D504': 0, 'D613': 0}

for r in c.execute("select id,resource_id,stem,analysis,answer,qtype,options from questions where pickable=1"):
    rid = r['resource_id']
    if rid in blocked:
        continue
    stem = r['stem'] or ''
    ana = r['analysis'] or ''
    ans = (r['answer'] or '').strip()
    qt = r['qtype'] or ''
    s_ns = re.sub(r'\s+', '', stem)

    # ---- 一路累积清洗 ----
    ns = stem
    if RE_PAGE.search(ns):
        ns = RE_PAGE.sub('', ns); hit['D108'] += 1
    if RE_WM.search(ns):
        ns = RE_WM.sub('', ns); hit['D110'] += 1
    if RE_AD.search(ns):
        ns = RE_AD.sub('', ns); hit['D120'] += 1
    if ns != stem:
        ns = re.sub(r'[ \t]+\n', '\n', ns)
        ns = re.sub(r'\n{3,}', '\n\n', ns).strip()
        if len(re.sub(r'\s+', '', ns)) >= 6:
            upd_stem.append((ns, r['id']))
        else:
            out_ids.add(r['id'])

    # ---- 解析清洗 ----
    if RE_WM.search(ana) or RE_PAGE.search(ana):
        na = RE_PAGE.sub('', RE_WM.sub('', ana))
        na = re.sub(r'\n{3,}', '\n\n', na).strip()
        if len(re.sub(r'\s+', '', na)) >= 10 and na != ana:
            upd_ana.append((na, r['id']))
            hit['D405'] += 1

    # ---- 选项 ----
    try:
        olist = [str(x) for x in json.loads(r['options'] or '[]')]
    except Exception:
        olist = []
    refs_here = RE_IMG.findall(stem) + RE_IMG.findall(' '.join(olist))
    if '如图' in s_ns and not refs_here and '图' in s_ns:
        out_ids.add(r['id']); hit['D504'] += 1

    # ---- 答案字段 ----
    if ans and len(ans) > len(s_ns) * 1.3 and len(s_ns) >= 10 and ans[:10] == s_ns[:10]:
        clear_ans.add(r['id']); hit['D305'] += 1
    if qt == 'judge' and ans and ans not in ('正确', '错误', '对', '错', '√', '×', 'T', 'F'):
        clear_ans.add(r['id']); hit['D312'] += 1
    if re.match(r'^[A-D]{4,}\s', ans):
        clear_ans.add(r['id']); hit['D313'] += 1

    # ---- 卷级 ----
    if rid in fail_ids:
        out_rid.add(rid); hit['D613'] += 1
    if rid in d501_rid:
        out_rid.add(rid); hit['D613'] += 0

clear_ans -= {q for _, q in upd_stem}
print('清洗题干 %d 题，清洗解析 %d 题，清答案 %d 题，单题出池 %d 题' % (
    len(upd_stem), len(upd_ana), len(clear_ans), len(out_ids)))
print('卷级出池 %d 卷（含 D501/D613），明细：%s' % (len(out_rid), hit))
print('D118 度符号 55 条按约定不动')

if not APPLY:
    print('\ndry-run，未改动。加 --apply 执行。')
else:
    n = 0
    for val, qid in upd_stem:
        c.execute('update questions set stem=? where id=?', (val, qid)); n += 1
    for val, qid in upd_ana:
        c.execute('update questions set analysis=? where id=?', (val, qid)); n += 1
    for qid in clear_ans:
        c.execute("update questions set answer='', has_answer=0 where id=?", (qid,)); n += 1
    for qid in out_ids:
        c.execute('update questions set pickable=0 where id=?', (qid,)); n += 1
    for rid in out_rid:
        c.execute("insert into pool_block(rid,level,reason,active) values(?,?,?,1)", (rid, 'B', 'qc:fixrest'))
        c.execute('update questions set pickable=0 where resource_id=?', (rid,)); n += 1
    c.commit()
    print('\n已提交 %d 处改动' % n)
c.close()
