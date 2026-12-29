# -*- coding: utf-8 -*-
"""数学题专项分析 —— 第三层：质量缺陷全量扫描"""
import sqlite3, json, re, sys, time
sys.path.insert(0, r"E:\jin\netclass")

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row

RE_FFFD = re.compile('\ufffd')
RE_LATEX = re.compile(r'(\$[^$]{1,80}\$|\\frac|\\sqrt|\\left|\\right|\\times|\\div|\\pm)')
RE_SQRT = re.compile(r'(√|\\sqrt|根号)')
RE_ANAMARK = re.compile(r'(【解析】|【答案】|【详解】|【分析】|【点睛】|故选|故答案为|考点[:：]|答案[:：]|解析[:：]|参考答案)')
RE_FIG = re.compile(r'(如图|下图|上图|图中|见图|图示|如图所)')
RE_PLACE = re.compile(r'题干缺失|题干为空|仅存答案')

N = 0
d = dict.fromkeys([
 'no_ans','ans_not_letter','opt_missing','opt_lt3','opt_bad_flag',
 'stem_lt8','stem_gt2500','stem_gt320_choice','stem_anas','stem_place',
 'fffd','latex','sqrt_txt','fig_nopic','img_ref','condbad','hasreason',
 'pick0','pick1'], 0)
buckets = {}  # 学段 x 缺陷
t0 = time.time()
cur = con.execute("""select q.id, q.qtype, q.stem, q.options, q.answer, q.images,
   q.has_answer, q.opts_bad, q.cond_bad, coalesce(q.cond_reason,'') cr, q.pickable,
   r.stage, r.grade
 from questions q join resources r on r.id=q.resource_id where r.subject='数学'""")
while True:
    rows = cur.fetchmany(50000)
    if not rows: break
    for r in rows:
        N += 1
        st = r['stem'] or ''
        ans = (r['answer'] or '').strip()
        try: opts = json.loads(r['options'] or '[]')
        except Exception: opts = None
        try: imgs = json.loads(r['images'] or '[]')
        except Exception: imgs = []
        qt = r['qtype']
        if r['pickable'] == 1: d['pick1'] += 1
        else: d['pick0'] += 1
        if not ans: d['no_ans'] += 1
        elif qt == 'choice' and ans.upper().strip(' .。、') not in tuple('ABCDE') and len(ans) <= 2:
            d['ans_not_letter'] += 1
        elif qt == 'choice' and len(ans) > 2 and re.sub(r'[A-Ea-e\s]', '', ans):
            d['ans_not_letter'] += 1
        if qt in ('choice', 'multi'):
            if opts is None: d['opt_bad_flag'] += 1
            elif len(opts) == 0: d['opt_missing'] += 1
            elif len(opts) < 3: d['opt_lt3'] += 1
        if len(st.strip()) < 8: d['stem_lt8'] += 1
        if len(st) > 2500: d['stem_gt2500'] += 1
        if qt == 'choice' and len(st) > 320: d['stem_gt320_choice'] += 1
        if RE_ANAMARK.search(st): d['stem_anas'] += 1
        if RE_PLACE.search(st): d['stem_place'] += 1
        if RE_FFFD.search(st): d['fffd'] += 1
        if RE_LATEX.search(st): d['latex'] += 1
        if RE_SQRT.search(st): d['sqrt_txt'] += 1
        if imgs: d['img_ref'] += 1
        if RE_FIG.search(st) and not imgs: d['fig_nopic'] += 1
        if r['cond_bad']: d['condbad'] += 1
        if r['cr']: d['hasreason'] += 1
print("扫描 %d 题，%.1fs\n" % (N, time.time()-t0))

LBL = [
 ('no_ans','答案为空'),('ans_not_letter','选择题答案非 A–E'),('opt_missing','选择题无选项'),
 ('opt_lt3','选择题选项<3'),('opt_bad_flag','选项 JSON 解析失败'),
 ('stem_lt8','题干<8 字'),('stem_gt2500','题干>2500 字'),('stem_gt320_choice','选择题题干>320 字'),
 ('stem_anas','题干含答案/解析标记'),('stem_place','占位题干'),
 ('fffd','含乱码替换符 U+FFFD'),('latex','残留 LaTeX 源码'),
 ('sqrt_txt','文本根号/√'),('fig_nopic','说"如图"但无图'),('img_ref','带图'),
 ('condbad','cond_bad 已判废'),('hasreason','有 cond_reason'),
]
print("--- 质量标志（可重叠，分母 %d）" % N)
for k, name in LBL:
    print("   %-24s %7d  %5.1f%%" % (name, d[k], 100.0*d[k]/N))
print("\n   pickable=1 %d / pickable=0 %d" % (d['pick1'], d['pick0']))

# cond_reason 分布
print("\n--- cond_reason 分布 Top15")
for r in con.execute("""select coalesce(nullif(trim(q.cond_reason),''),'(空)') c, count(*) n
 from questions q join resources r on r.id=q.resource_id
 where r.subject='数学' and coalesce(trim(q.cond_reason),'')<>''
 group by c order by n desc limit 15"""):
    print("   %-46s %6d" % (r[0][:46], r[1]))

# 交叉：学段 x 无答案 / 无图说如图
print("\n--- 学段交叉")
for r in con.execute("""select coalesce(nullif(trim(r.stage),''),'(空)') s, count(*) n,
   sum(case when coalesce(trim(q.answer),'')='' then 1 else 0 end) noans,
   sum(case when q.pickable=1 then 1 else 0 end) pk
 from questions q join resources r on r.id=q.resource_id where r.subject='数学'
 group by s order by n desc"""):
    print("   %-6s %8d  无答案 %7d (%4.1f%%)  可组卷 %7d (%4.1f%%)" % (
        r[0], r[1], r[2], 100.0*r[2]/r[1], r[3], 100.0*r[3]/r[1]))
con.close()
