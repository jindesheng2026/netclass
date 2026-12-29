# -*- coding: utf-8 -*-
"""
D508 题干式子塌陷族 语义槽位五档分层扫描（只读，不写库）。
报单 #1921671：比例/方程式子系数层塌陷——条件式与所求式抽空，文本层只剩
「若 = ，则 的值为」+ 尾行无中文的字母数字碎片；答案乱码占位（/0.4）。

分层口径（参照 §191.3 逐字换行族：宽松档 → 收紧档 → 抽样误报归类）：
  L1 语义空槽   ：条件槽/所求槽任一紧邻段无数学内容（学科数理化）。
  L2 式子骨架   ：L1 且出现空等式(=两侧紧邻段均无数学内容) 或 尾行字母碎片，且无硬排除。
  L3 双槽空+佐证：L2 且 条件槽与所求槽均空，且 答案乱码/解析空/解析中文≤10。
  L4a 空等式    ：L3 且空等式命中（式子塌陷最硬物证）。
  L4b 尾碎片    ：L3 且仅尾行字母碎片命中（非空等式）。
硬排除（归另族，不入 L2 及以下）：答题空位、口算/竖式指令、题干挂图、多条目①②③、
  有选项、首句已有完整等式(跨行完整式误判)、讲义/阅读材料段串入。

边界（与 §191.3 同构）：正则切段不能干净区分「讲义/阅读段后段空等式」「逐字换行碎片」
  「理化应用题计算式换行」与真塌陷；收紧档干净率未达接闸标准，不接出池闸、不自动删/回填，
  L3 及以上入人工看图台账回源重建。
用法：python tools/d508_semantic_tier_scan.py
输出：data/export/_d508_语义分层_<date>.csv（仅 L3/L4a/L4b 全量）
"""
import csv, os, re, json, sqlite3, datetime, sys, io
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db'); EXP = os.path.join(ROOT, 'data', 'export')

IMG = re.compile(r'【IMG:[^】]*】|【FIG:[^】]*】')
PUNC = u'，,。．、；;：:（）()【】[]\u3000 \t'
# CONTENT：数学内容主体（字母/数字/根式/度数）；单独运算符或等号不算内容。
CONTENT = re.compile(r'[a-zA-Z0-9\U0001D400-\U0001D4A3√°]')
MATH = re.compile(r'[a-zA-Z0-9\U0001D400-\U0001D4A3√°≤≥≠<>±÷×²³¹⁰¹²³⁴⁵⁶⁷⁸⁹⁻−/]')
COND = re.compile(r'若|已知|设|由|根据|如果|因为|对于')
TARGET = re.compile(r'的值|代数式|等于|结果是|比较|大小|范围|是多少')
SPLIT = re.compile(r'[，,。．、；;：:（）()\n\r]')
SCI = ('数学', '物理', '化学', '生物', '科学')
LECT = re.compile(r'知识点归纳|【知识点|性质[0-9]|阅读下列|依照上述|阅读解题过程|解题过程，然后')

def clean(s): return IMG.sub('', s or '')
def hm(x): return bool(CONTENT.search(x or ''))
def cond_slot(t):
    for m in COND.finditer(t):
        seg = SPLIT.split(t[m.end():])[0].strip(PUNC)
        if not hm(seg): return True
    return False
def target_slot(t):
    for m in TARGET.finditer(t):
        pre = SPLIT.split(t[:m.start()])[-1].strip(PUNC)
        if not hm(pre): return True
    return False
def empty_eq(t):
    for m in re.finditer(r'[=＝]', t):
        pre = SPLIT.split(t[:m.start()])[-1].strip(PUNC)
        post = SPLIT.split(t[m.end():])[0].strip(PUNC)
        if not hm(pre) and not hm(post): return True
    return False
def first_sentence_eq(t):
    head = re.split(r'[？?。\n]', t, maxsplit=1)[0]
    for m in re.finditer(r'[=＝]', head):
        pre = SPLIT.split(head[:m.start()])[-1].strip(PUNC)
        post = SPLIT.split(head[m.end():])[0].strip(PUNC)
        if hm(pre) and hm(post): return True
    return False
def tail_frag(t):
    lines = [x.strip() for x in clean(t).split('\n') if x.strip()]
    if not lines: return False
    last = lines[-1]; zh = len(re.findall(r'[\u4e00-\u9fff]', last))
    return bool(zh == 0 and re.search(r'[a-zA-Z\U0001D400-\U0001D4A3]', last) and len(last) <= 24)
def ans_garble(a):
    a = re.sub(r'\s', '', clean(a))
    if not a: return False
    if '\ufffd' in a: return True
    if re.match(r'^/[0-9.]', a): return True
    if re.fullmatch(r'[/\\=+\-×÷·、，,．。0-9.%°]+', a): return True
    if len(a) <= 2 and not re.search(r'[\u4e00-\u9fffA-Za-z]', a): return True
    return False

BLANK = re.compile(r'[（(]\s*[)）]|□|_{2,}|＿{2,}')
ORAL = re.compile(r'直接写出得数|直接写得数|口算|看谁算|竖式计算|竖式|递等式|简便方法|解方程|解不等式|计算下面|求下列|脱式计算')
MULTI = re.compile(r'[①②③④⑤⑥⑦⑧⑨⑩]|（[1-9]）|\([1-9]\)')

def excl_reason(t, has_img, multi, nopt):
    if BLANK.search(t): return '答题空位'
    if ORAL.search(t): return '口算/指令'
    if has_img: return '题干挂图'
    if multi: return '多条目'
    if nopt >= 2: return '有选项'
    if first_sentence_eq(t): return '首句完整等式'
    if LECT.search(t): return '讲义/阅读段'
    return ''

# 人工逐条定性（20261218，L3 全量 52 行）：真塌陷=式子层抽空/碎片，题干不可判；噪声=另族误报。
TRUE_COLLAPSE = {1269162,1269766,1269786,1489464,1565177,1565274,1841077,1842924,1848705,1848722,
 1848730,1869821,1872432,1881932,1888727,1894526,1902171,1913807,1921671,1921445,1923118,
 1923484,1924113,1924966,1926635,1931532,1932339,2084072,2131670,2131701,2131961,2131999,
 2133243,2147896,2147974,2163479,2170644,2179393,2196670,2227036,2227066,2229482,2229520}
NOISE_TYPE = {
 244901:'应用题+思路引导段串入',453005:'讲义段',972128:'物理应用题计算式换行',
 979186:'物理应用题计算式换行',1489371:'逐字换行族(§191.3)',1489717:'逐字换行族(§191.3)',
 1492900:'逐字换行族(§191.3)',1605243:'化学应用题计算式换行',1609387:'讲义段',
 1647153:'讲义段-代数式定义',1659135:'物理答题空位',1725560:'讲义段-代数式定义',
 1747824:'讲义段-代数式定义',1869518:'乱码族B06(í/î)',1873254:'新定义完整式',
 1876512:'完整平方和式',1877322:'完整平方和式',1895104:'材料逐字换行',1895126:'材料逐字换行',
 1901613:'图形规律完整式',1903626:'几何完整式',2131032:'题干完整+大题号串入',
 2131054:'题干完整+大题号串入',2175179:'题干完整+大题号串入',2177315:'题干完整+大题号串入',
 2178148:'题干完整+大题号串入',2192852:'题干完整分式碎片',2254771:'讲义段',2255536:'题干完整式',
 2259550:'阅读材料碎片'}

con = sqlite3.connect(r'file:%s?mode=ro' % DB, uri=True, timeout=120); con.row_factory = sqlite3.Row
golden = {r[0] for r in con.execute("SELECT qid FROM golden_truth")}
answers = {r[0] for r in con.execute("SELECT question_id FROM answers")}
EXEMPT = {1203066, 1202862, 1048129, 143400, 807060}
rows = con.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.pickable,r.subject
 FROM questions q LEFT JOIN resources r ON r.id=q.resource_id""").fetchall()

cnt = Counter(); cntp = Counter(); excl_cnt = Counter(); out = []
for r in rows:
    raw = r['stem'] or ''; t = clean(raw); subj = r['subject'] or ''
    if not any(k in subj for k in SCI): continue
    has_img = bool(IMG.search(raw)); multi = bool(MULTI.search(t))
    try: opts = json.loads(r['options'] or '[]')
    except: opts = []
    ce, te = cond_slot(t), target_slot(t)
    if not (ce or te): continue
    reason = excl_reason(t, has_img, multi, len(opts))
    eq, frag = empty_eq(t), tail_frag(raw)
    g = ans_garble(r['answer']); ana = r['analysis'] or ''
    az = len(re.findall(r'[\u4e00-\u9fff]', clean(ana)))
    pool = r['pickable'] == 1
    if reason:
        excl_cnt[reason] += 1
        continue
    cnt['L1'] += 1; cntp['L1'] += pool
    if not (eq or frag): continue
    cnt['L2'] += 1; cntp['L2'] += pool
    if not (ce and te and (g or len(ana) == 0 or az <= 10)): continue
    cnt['L3'] += 1; cntp['L3'] += pool
    tier = 'L4a-空等式' if eq else 'L4b-尾碎片'
    cnt[tier] += 1; cntp[tier] += pool
    verdict = '真塌陷' if r['id'] in TRUE_COLLAPSE else '噪声'
    ntype = NOISE_TYPE.get(r['id'], '')
    out.append(dict(tier=tier, verdict=verdict, noise_type=ntype, id=r['id'], rid=r['resource_id'],
        seq=r['seq'], qtype=r['qtype'], subj=subj, pick=int(pool),
        golden=1 if r['id'] in golden else 0, ans_bind=1 if r['id'] in answers else 0,
        exempt=1 if r['id'] in EXEMPT else 0, has_img=int(has_img), multi=int(multi),
        nopt=len(opts), ana_len=len(ana), ana_zh=az, eq=int(eq), frag=int(frag),
        ans=(r['answer'] or '')[:24].replace('\n', '\\n'), stem=raw[:120].replace('\n', '\\n')))

ts = datetime.date.today().strftime('%Y%m%d')
path = os.path.join(EXP, f'_d508_语义分层_{ts}.csv')
cols = ['tier','verdict','noise_type','id','rid','seq','qtype','subj','pick','golden','ans_bind','exempt',
        'has_img','multi','nopt','ana_len','ana_zh','eq','frag','ans','stem']
with open(path, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
    for x in out: w.writerow({k: x[k] for k in cols})

for k in ['L1','L2','L3','L4a-空等式','L4b-尾碎片']:
    print(f"{k}: 总{cnt[k]} 在池{cntp[k]}")
print("\n硬排除构成（L1 内）:", dict(excl_cnt))
for t in ['L4a-空等式','L4b-尾碎片']:
    v = [x for x in out if x['tier'] == t]
    tp = [x for x in v if x['pick'] == 1]
    tc = [x for x in tp if x['verdict'] == '真塌陷']
    print(f"  {t}: 总{len(v)} 在池{len(tp)} 真塌陷(在池){len(tc)} 干净率{len(tc)/len(tp)*100:.0f}% "
          f"golden{sum(x['golden'] for x in v)} ans{sum(x['ans_bind'] for x in v)}")
vp = [x for x in out if x['pick'] == 1]
print(f"L3 在池合计 {len(vp)}，真塌陷 {sum(x['verdict']=='真塌陷' for x in vp)}，噪声 {sum(x['verdict']=='噪声' for x in vp)}")
print("噪声构成:", dict(Counter(x['noise_type'] for x in vp if x['verdict'] == '噪声')))
print("台账:", path, "共", len(out), "行")
con.close()
