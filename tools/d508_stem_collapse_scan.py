# -*- coding: utf-8 -*-
"""
D508 题干式子塌陷族分类扫描（只读，不写库）。
报单 #1921671：题干比例/方程式子系数层塌陷——条件式与所求式抽空，文本层只剩
「若 = ，则 的值为」+ 尾行无中文的字母数字碎片；答案乱码占位（/0.4）；解析文字
同样塌陷成碎片行（解析图可能在位）。现有 qa 闸门无「等式空位/所求位空位」判据，漏检。

分级（判据见 解析规则.md §193）：
  A-双塌陷强候选：条件引导词后空等式（两侧紧邻段均无字母数字）+ 尾行碎片 + 所求位空位；
                 无题干挂图、非多选/无选项；答案乱码或解析空/解析中文极少 → 回源看图重建候选。
  B-边界看图：空等式 +（尾碎片 或 所求空位）之一 → 人工看图区分真塌陷/跨行碎片噪声。
  C-等式空位待核：仅命中空等式，噪声为主（题干完整、跨行下标/分式误判），不接闸。
  留档-题干挂图：条件式在【IMG】图内，文本碎片为图注残留，题面可用。
  留档-多选/选项：多条目①②③或选择题，另族口径。

边界：文本正则不可靠区分「答题空位(括号/下划线)」「口算/单位换算」「行内跨行分式」与真塌陷；
A 桶亦须回源看图复核，不自动删除、不回填方程/符号、不借解析反推题干原式。
用法：python tools/d508_stem_collapse_scan.py
输出：data/export/_d508_题干式子塌陷候选_<date>.csv
"""
import csv, os, re, json, sqlite3, datetime, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db'); EXP = os.path.join(ROOT, 'data', 'export')

IMG = re.compile(r'【IMG:([^】]*)】|【FIG:([^】]*)】')
PUNC = u'，,。．、；;：:（）()【】[]\u3000 \t'
CONDW = re.compile(r'若|已知|设|由|根据|因为|如果|那么')

def clean(s): return IMG.sub('', s or '')
def letters(t): return re.findall(r'[a-zA-Z0-9√°≤≥≠]', t)

def empty_eq(s):
    """条件引导词后的空等式：两侧紧邻段都无字母/数字（只剩中文连接词或空）。"""
    t = clean(s); hits = []
    for m in re.finditer(r'[=＝]', t):
        pre = re.split(r'[，,。．、；;：:（）()\n\r]', t[:m.start()])[-1].strip(PUNC)
        post = re.split(r'[，,。．、；;：:（）()\n\r]', t[m.end():])[0].strip(PUNC)
        zh_pre = re.sub(r'[a-zA-Z0-9\s=＝≠≤≥<>±√°·]', '', pre)
        zh_post = re.sub(r'[a-zA-Z0-9\s=＝≠≤≥<>±√°·]', '', post)
        if CONDW.search(zh_pre + zh_post) and not letters(pre) and not letters(post):
            hits.append((pre, post))
    return hits

def tail_frag(stem):
    lines = [x.strip() for x in clean(stem).split('\n') if x.strip()]
    if not lines: return False, ''
    last = lines[-1]
    zh = len(re.findall(r'[\u4e00-\u9fff]', last))
    if zh == 0 and re.search(r'[a-zA-Z0-9]', last) and len(last) <= 24:
        return True, last
    return False, ''

def target_blank(stem):
    t = clean(stem)
    pats = [r'则\s+的?\s*值为', r'代数式\s+的?\s*值', r'那么\s+等于', r'求\s+代数式?\s*的?值',
            r'结果是?\s*[．.]', r'求\s+的?\s*值']
    return any(re.search(p, t) for p in pats)

def ans_garble(ans):
    a = re.sub(r'\s', '', clean(ans))
    if not a: return False, ''
    if '\ufffd' in a: return True, 'FFFD'
    if re.match(r'^/[0-9.]', a): return True, '斜杠起头'
    if re.fullmatch(r'[/\\=+\-×÷·、，,．。0-9.%°]+', a): return True, '纯符号'
    if len(a) <= 2 and not re.search(r'[\u4e00-\u9fffA-Za-z]', a): return True, '短占位'
    return False, ''

BLANK_SLOT = re.compile(r'[（(]\s*[)）]|□|_{2,}|＿{2,}')
ORAL = re.compile(r'直接写出得数|直接写得数|口算|看谁算|竖式计算|竖式|递等式|简便方法|解方程|解不等式|计算下面|求下列|脱式计算')
MULTI = re.compile(r'[①②③④⑤⑥⑦⑧⑨⑩]|（[1-9]）|\([1-9]\)')

con = sqlite3.connect(r'file:%s?mode=ro' % DB, uri=True, timeout=120); con.row_factory = sqlite3.Row
golden = {r[0] for r in con.execute("SELECT qid FROM golden_truth")}
answers = {r[0] for r in con.execute("SELECT question_id FROM answers")}
EXEMPT = {1203066, 1202862, 1048129, 143400, 807060}

rows = con.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.pickable,r.subject
 FROM questions q LEFT JOIN resources r ON r.id=q.resource_id""").fetchall()
out = []
for r in rows:
    raw = r['stem'] or ''; t = clean(raw)
    if BLANK_SLOT.search(t) or ORAL.search(t): continue
    eq = empty_eq(raw)
    if not eq: continue
    e, de = tail_frag(raw)
    g, dg = ans_garble(r['answer'])
    tb = target_blank(raw)
    has_img = len(IMG.findall(raw)) > 0
    multi = bool(MULTI.search(t))
    try: opts = json.loads(r['options'] or '[]')
    except: opts = []
    ana = r['analysis'] or ''
    ana_zh = len(re.findall(r'[\u4e00-\u9fff]', clean(ana)))
    if has_img:
        grade = '留档-题干挂图'
    elif multi or len(opts) >= 2:
        grade = '留档-多选/选项'
    elif eq and e and tb:
        grade = 'A-双塌陷强候选' if (g or len(ana) == 0 or ana_zh <= 10) else 'B-边界看图'
    elif eq and (e or tb):
        grade = 'B-边界看图'
    else:
        grade = 'C-等式空位待核'
    out.append(dict(grade=grade, id=r['id'], rid=r['resource_id'], seq=r['seq'], qtype=r['qtype'],
        subj=r['subject'] or '', pick=r['pickable'], golden=1 if r['id'] in golden else 0,
        ans_bind=1 if r['id'] in answers else 0, exempt=1 if r['id'] in EXEMPT else 0,
        has_img=int(has_img), multi=int(multi), nopt=len(opts), ana_len=len(ana), ana_zh=ana_zh,
        eq=len(eq), tb=int(tb), ans=(r['answer'] or '')[:24].replace('\n', '\\n'), frag=de,
        stem=raw[:120].replace('\n', '\\n')))

from collections import Counter
ts = datetime.date.today().strftime('%Y%m%d')
path = os.path.join(EXP, f'_d508_题干式子塌陷候选_{ts}.csv')
cols = ['grade','id','rid','seq','qtype','subj','pick','golden','ans_bind','exempt','has_img','multi',
        'nopt','ana_len','ana_zh','eq','tb','ans','frag','stem']
with open(path, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
    for x in out: w.writerow({k: x[k] for k in cols})

print("分级:", dict(Counter(x['grade'] for x in out)))
for g in ['A-双塌陷强候选','B-边界看图','C-等式空位待核','留档-题干挂图','留档-多选/选项']:
    v = [x for x in out if x['grade'] == g]; pool = [x for x in v if x['pick'] == 1]
    print(f"  {g}: 总{len(v)} 在池{len(pool)} golden{sum(x['golden'] for x in v)} ans{sum(x['ans_bind'] for x in v)}")
print("台账:", path, "共", len(out), "行")
con.close()
