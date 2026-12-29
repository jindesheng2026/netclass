# -*- coding: utf-8 -*-
"""D502 纯占位答案回解析回填 —— 只读探测
识别：answer 为占位（占位词/纯标点/空）、analysis 非空；
从解析尾部锚点抽候选答案，跑高置信判定；分桶统计 + 抽样。
用法：python tools/d502_ans_backfill.py [--apply]
"""
import sqlite3, re, os, csv, sys, json, datetime

DB = r"E:\jin\netclass\data\app.db"
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

PH_WORDS = {'见试题解答内容','见详解','见解析','答案见解析','答案见详解','答案略','略','略解','无','解答','答案','祥解','答案：略','答案:略'}
ANCHOR = re.compile(r'故答案为|故答案是|答案为|答案是|答案[:：]|故选\s*[:：]?|所以答案')
CUT = re.compile(r'【点评|【点睛|【分析|【解析|本题主要考查|这种类型|意在|口诀|要求学生|易错点|共\s*\d+\s*小题|[\n]\s*\d+\s*[．.、]')
LETTER = re.compile(r'^\s*([A-D])')

def is_placeholder(a):
    a = (a or '').strip()
    if not a: return 'empty'
    if a in PH_WORDS: return 'word'
    if re.fullmatch(r'[．.、，。\s\-_/（）()]+', a): return 'punct'
    return None

def nz(s): return re.sub(r'\s+', '', s or '')

def pick_from_analysis(analysis, qtype, stem):
    body = analysis
    m = ANCHOR.search(body)
    if m:
        body = body[m.end():]
    body = CUT.split(body)[0]
    body = body.lstrip('】]）)。，、；:： \t\n').strip()
    if not body: return None
    if len(re.findall(r'(?:^|[\s\n])[A-D]\s*[．.、]', body[:260])) >= 2: return None
    if qtype == 'choice':
        lm = LETTER.match(body)
        if lm: return lm.group(1)
        m2 = re.search(r'故选\s*[:：]?\s*([A-D])', body)
        if m2: return m2.group(1)
        return None
    body = re.sub(r'\s*\n\s*', ' ', body).strip()[:300]
    if len(nz(body)) < 1: return None
    if stem and nz(body)[:20] and nz(body)[:20] in nz(stem)[:60]: return None
    return body

FRAME_RE = re.compile(r'答[:：]?\s*[（(]\s*\d\s*[）)]|Page\s*\d|答案解析|of\s*\d|第\s*\d\s*页')

def confident(ans, qtype):
    if not ans: return False
    key = nz(ans)
    if ans.lstrip().startswith('【考点】') or ans.lstrip().startswith('【解析】') or ans.lstrip().startswith('【点评】'): return False
    if qtype == 'choice': return bool(re.fullmatch(r'[A-D]{1,2}', key))
    if qtype in ('solve', 'fill') and re.fullmatch(r'[A-D][．.。]?', key): return False  # 解答/填空抽到单字母多为串位
    if qtype == 'solve' and re.search(r'故选', ans): return False
    if not (1 <= len(key) <= 20): return False
    if re.search(r'见解析|证明|略|相同|无法确定|分析|因为|所以|题意|综上|页', ans): return False
    if re.search(r'作答即可|根据.{0,12}作答|依据.{0,12}填空|排序|分类|比较作答|参考|详见|提示|思路|方法即可|即可作答', ans): return False
    if ans.lstrip().startswith('【IMG:'): return False
    if key.count('=') > 2: return False
    if re.fullmatch(r'\d{7,}', key): return False  # 长数字串多为题号/编号串入，非答案
    if FRAME_RE.search(ans): return False
    return bool(re.search(r'[0-9A-Za-zπ°]', key)) or key in ('对','错','正确','错误')

rows = con.execute("""select id,resource_id,qtype,stem,answer,analysis,options,pickable,coalesce(has_answer,0)
 from questions where coalesce(length(trim(coalesce(analysis,''))),0)>0""").fetchall()

from collections import Counter
bucket = Counter(); pk_ok = Counter(); samples = {'high': [], 'low': []}
plan_choice = []; plan_rest = []
for qid, rid, qtype, stem, ans, ana, opts, pickable, ha in rows:
    ph = is_placeholder(ans)
    if not ph: continue
    cand = pick_from_analysis(ana, qtype, stem)
    conf = confident(cand, qtype) if cand else False
    if not conf:
        bucket['low'] += 1; pk_ok['low'] += pickable or 0
        continue
    bucket['high'] += 1; pk_ok['high'] += pickable or 0
    if len(samples['high']) < 12: samples['high'].append((qid, rid, qtype, (stem or '')[:30], (ans or '')[:12], cand[:40]))
    try: n_opt = len(json.loads(opts or '[]'))
    except Exception: n_opt = 0
    row = (qid, rid, qtype, pickable, n_opt, cand, ph)
    if qtype == 'choice': plan_choice.append(row)
    else: plan_rest.append(row)

print('有解析且答案占位：')
for k, v in bucket.most_common(): print(f'  {k:6s} {v:6d}  在池 {pk_ok[k]:6d}')
print('choice 候选', len(plan_choice), ' 其余(fill/solve/judge)候选', len(plan_rest))
print('--- choice 样本')
for s in samples['high'][:8]: print('  ', s)

os.makedirs(r"E:\jin\netclass\data\export", exist_ok=True)
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
def dump(name, data):
    p = r"E:\jin\netclass\data\export\%s_%s.csv" % (name, stamp)
    with open(p, 'w', newline='', encoding='utf-8-sig') as fp:
        w = csv.writer(fp); w.writerow(['qid','rid','qtype','pickable','n_opt','cand','ph'])
        for x in data: w.writerow(x)
    return p, len(data)
p1, n1 = dump("d502_choice_可回填候选", plan_choice)
p2, n2 = dump("d502_fillsolve_待复核", plan_rest)
print('清单', p1, n1, '|', p2, n2)

if APPLY:
    now = datetime.datetime.now().isoformat(timespec="seconds")
    done = 0
    for qid, rid, qtype, pickable, n_opt, cand, ph in plan_choice:
        if pickable != 1 or n_opt < 4: continue
        old = con.execute("select answer from questions where id=?", (qid,)).fetchone()
        con.execute("insert into _warn_bak(qid,field,old_len,old,at) values (?,?,?,?,?)",
                    (qid, "answer", len(old[0] or ""), old[0], now))
        con.execute("update questions set answer=?, has_answer=1 where id=?", (cand, qid))
        con.execute("""update quality_flags set active=0 where qid=? and flag in
            ('answer_missing','answer_nulled','answer_trimmed','ans_empty_bracket')""", (qid,))
        con.execute("insert into q_review_log(qid,rid,code,action,detail,uid,at) values (?,?,?,?,?,?,?)",
                    (qid, rid, "D502", "ans_fill", "choice 字母由解析锚点回填", "d502_ans_backfill", now))
        done += 1
    con.commit()
    print('APPLY 回填 choice', done, '条')
    q1 = lambda s: con.execute(s).fetchone()[0]
    print('在池', q1("select sum(pickable) from questions"),
          '| 在池带flag', q1("""select count(*) from quality_flags f join questions q on q.id=f.qid
           where f.active=1 and q.pickable=1"""))
con.close()