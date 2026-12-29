# -*- coding: utf-8 -*-
"""七年级数学病害分批扫描器（L1 规则筛查，dry-run 只出台账不改库）。
用法：
  python tools\\g7_scan.py            扫七年级数学，出汇总+明细 CSV
  python tools\\g7_scan.py --subject 数学 --stage 初中 --grade 七
并行：multiprocessing 按 id 分片，复用 issue_scan / qc_scan 既有正则。
"""
import sqlite3, os, re, csv, json, sys, datetime, multiprocessing as mp
from collections import Counter, defaultdict

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
EXP = os.path.join(ROOT, 'data', 'export')
TODAY = datetime.date.today().strftime('%Y%m%d')

# ---------- 判据正则（复用既有扫描器口径） ----------
ANS_HEAD = re.compile(r'【(答案|解析|详解|分析|点睛|考点|解答|点评)】|(?:^|\n)\s*(答案|解析|详解)\s*[:：]|解析\s*[:：]|答案\s*[:：]')
WATER = re.compile(r'学科网|zxxk\.com|菁优网|组卷网|21世纪教育网|百度文库|道客巴巴|原创力文档|豆丁网|加微|微信|QQ[:：]?\s*\d|客服|xkb1|www\.|\.com|\.cn')
BOILER = re.compile(r'第\s*\d+\s*页\s*[，,]\s*共\s*\d+\s*页|\d+\s*/\s*\d+\s*更多|更多[^\n。]{0,12}资料[^\n。]*[。\n]?|更多深圳中考升学资讯|密封线|装订线|条形码')
QLABEL = re.compile(r'^\s*([A-DＡ-Ｄ])\s*[．.、]\s*(\S.*)$')
SECHEAD = re.compile(r'[一二三四五六七八九]\s*[、．.]\s*(选择|填空|计算|解答|判断|作图|操作|应用|阅读|实验|简答|综合|分析|探究)')
METASTEM = re.compile(r'^(命题范围|命题人|命题学校|命题单位|测试范围|考试范围|难度系数|审核人|满分|考试时间|答题时间|答卷时间|用时|注意事项|试卷说明|考试结束后|本试卷|本卷共|考生)')
FFFD = re.compile(r'�|Ä|í|ì|î|ï|£|ý|þ')
IMG_TAG = re.compile(r'【IMG:([^】]*)】')
NUMDUP = re.compile(r'^\s*(\d{1,2})\s*[．.、]\s*(?=\1\s*[．.、])')
R07_TAIL = re.compile(r'(（\s*）|\(\s*\)|（\s*　\s*）)\s*[．.。]?\s*$')
R07_SEL = re.compile(r'下列|以下|说法|正确|错误|属于|不属于|符合|不符合|可以是|可能是|是（|能（')

def grade_of(path):
    p = path or ''
    if re.search(r'七年级|初一|7下|7上|七下|七上|7年级', p): return '七'
    if re.search(r'八年级|初二|8下|8上|八下|八上|8年级', p): return '八'
    if re.search(r'九年级|初三|9下|9上|九下|九上|9年级', p): return '九'
    return 'x'

def parse_opts(opts):
    try:
        return json.loads(opts) if opts and opts.strip().startswith('[') else []
    except Exception:
        return []

def ana_dup(ana):
    t = ana or ''
    if len(t) < 40: return False
    parts = re.split(r'([。；;！？!?\n．.])', t)
    seen, dups = set(), 0
    TAG = re.compile(r'^【(点评|分析|详解|答案|点睛|考点|解答)】')
    for k in range(0, len(parts) - 1, 2):
        s = parts[k].strip()
        if len(s) >= 16 and not TAG.match(s):
            if s in seen: dups += 1
            else: seen.add(s)
    return dups > 0

# 桶码 -> (名称, 动作分级)  动作: drop=出池 / clean=可自动修 / source=须回源 / mark=已标记待核
BUCKETS = {
    'B01_空题干': ('题干为空或过短', 'drop'),
    'B02_答案等于题干': ('答案整段等于题干', 'drop'),
    'B03_题干混入答案区': ('题干含【答案】/解：/答：等答案段', 'clean'),
    'B04_题干水印广告': ('题干含水印、网址、加微、二维码引流', 'source'),
    'B04b_解析引流尾行': ('解析尾部夹带"更多资料/微信"引流残行', 'clean'),
    'B05_页脚卷名': ('页脚页码/密封线/卷名行夹入题干', 'clean'),
    'B06_乱码残文': ('含 FFFD/Ä/íìîï/£ 等 cmap 残文', 'source'),
    'B07_选项不足或空': ('choice 选项<2 或含空元素', 'source'),
    'B08_选项重复': ('选项列表内重复', 'source'),
    'B09_选项内嵌字母': ('选项文本内嵌 A./B. 标签', 'clean'),
    'B10_答案超选项': ('choice 答案字母数超过选项数', 'source'),
    'B11_选择题答案非字母': ('choice 答案不是 A-D（R15）', 'source'),
    'B12_题干只剩选项': ('题干整段就是 A./B./C./D.', 'drop'),
    'B13_题干串下一大题': ('题干串入后续大题栏目/题号刷屏', 'clean'),
    'B14_IMG标记断头': ('【IMG: 标记未闭合或引用空', 'source'),
    'B15_解析句级重复': ('解析内 ≥12 字句子重复', 'clean'),
    'B16_答案整图': ('answer 整段是图片引用无文字结论', 'source'),
    'B17_无答案但解析有结论': ('ha=0 但解析含"故答案为"（R16）', 'source'),
    'B18_题干元信息残题': ('题干只剩命题人/范围/分值等元信息', 'drop'),
    'B19_纯数字乱码': ('题干纯数字/标点、无实质内容', 'drop'),
    'B20_悬空结尾': ('题干以空括号/冒号/残等式悬空收尾', 'source'),
    'B21_答案为标签无结论': ('answer 整段是【知识点】/【考点】标签，无数值或字母结论', 'source'),
}

def inspect(q):
    qid, rid, seq, qt, stem, opts, ans, ana, images, ha, pick, fin, opts_bad, cond_bad, txt_reason, cond_reason, dup = q
    stem = stem or ''; opts = opts or ''; ans = ans or ''; ana = ana or ''
    s = stem; a = ans.strip()
    hits = []
    arr = parse_opts(opts)
    # 已打标记：原样归桶，便于和旧台账对齐
    if opts_bad == 1: hits.append('B07_选项不足或空')
    if cond_bad == 1: hits.append('B17_无答案但解析有结论' if cond_reason and '答案不完整' in cond_reason else 'B07_选项不足或空')
    if not s.strip():
        hits.append('B01_空题干')
    elif len(re.sub(r'\s', '', IMG_TAG.sub('', s))) < 6:
        hits.append('B01_空题干')
    if a and len(a) >= 6 and a == s.strip():
        hits.append('B02_答案等于题干')
    if ANS_HEAD.search(s):
        hits.append('B03_题干混入答案区')
    if WATER.search(s):
        hits.append('B04_题干水印广告')
    elif WATER.search(ana):
        hits.append('B04b_解析引流尾行')
    if BOILER.search(s):
        hits.append('B05_页脚卷名')
    if FFFD.search(s) or FFFD.search(ans) or FFFD.search(ana):
        hits.append('B06_乱码残文')
    if qt == 'choice':
        if len(arr) < 2: hits.append('B07_选项不足或空')
        elif any(not (x or '').strip() for x in arr): hits.append('B07_选项不足或空')
        elif len(set(arr)) < len(arr): hits.append('B08_选项重复')
        else:
            labels = [QLABEL.match(x or '') for x in arr]
            if all(labels): hits.append('B09_选项内嵌字母')
        if a and re.fullmatch(r'[A-Da-d]{1,4}', a) and arr:
            if max(ord(c.upper()) - 64 for c in a) > len(arr): hits.append('B10_答案超选项')
        if a and not re.fullmatch(r'[A-Da-d]{1,4}', a): hits.append('B11_选择题答案非字母')
    if re.match(r'A\s*[.．、][^\n]*\n\s*B\s*[.．、][^\n]*\n\s*C\s*[.．、]', s.replace('\r','').strip()):
        hits.append('B12_题干只剩选项')
    if SECHEAD.search(s) and SECHEAD.search(s).start() > 15:
        hits.append('B13_题干串下一大题')
    if METASTEM.match(s) and len(s.strip()) < 30 and not re.search(r'[？?（(]', s):
        hits.append('B18_题干元信息残题')
    if re.fullmatch(r'[0-9０-９\s．.、]+', s.strip()) and len(s.strip()) < 25:
        hits.append('B19_纯数字乱码')
    # IMG 断头：【IMG: 后无 】
    if re.search(r'【IMG:[^】]*$', s.strip()) or re.search(r'【IMG:[^】]*$', ana.strip()):
        hits.append('B14_IMG标记断头')
    if ana_dup(ana):
        hits.append('B15_解析句级重复')
    if a and IMG_TAG.fullmatch(a.strip()):
        hits.append('B16_答案整图')
    if re.match(r'^\s*【(知识点|考点|分析|详解|点评)】', a) and not re.search(r'[A-Da-d0-9]', re.sub(r'【[^】]*】','',a)):
        hits.append('B21_答案为标签无结论')
    if ha == 0 and '故答案为' in ana:
        hits.append('B17_无答案但解析有结论')
    tail = re.sub(r'[．.。；;：:\s]+$', '', s)
    if R07_TAIL.search(tail) and not arr and len(re.sub(r'\s','',IMG_TAG.sub('',tail))) >= 6 and R07_SEL.search(tail):
        hits.append('B20_悬空结尾')
    return qid, rid, seq, qt, s[:80].replace('\n',' '), sorted(set(hits))

def load():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    res = {r['id']: (r['path'], r['dup_of']) for r in c.execute("SELECT id,path,dup_of FROM resources WHERE stage='初中' AND subject='数学'")}
    g7 = [rid for rid,(p,_) in res.items() if grade_of(p) == '七']
    ph = ','.join('?'*len(g7))
    rows = c.execute(f"""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,
        has_answer,pickable,is_final,COALESCE(opts_bad,0) opts_bad,COALESCE(cond_bad,0) cond_bad,
        txt_reason,cond_reason FROM questions WHERE resource_id IN ({ph})""", g7).fetchall()
    data = []
    for r in rows:
        dup = res[r['resource_id']][1]
        inpool = (r['has_answer']==1 and r['pickable']==1 and r['is_final']==1 and r['opts_bad']==0 and dup is None)
        data.append((r['id'],r['resource_id'],r['seq'],r['qtype'],r['stem'],r['options'],r['answer'],
                     r['analysis'],r['images'],r['has_answer'],r['pickable'],r['is_final'],
                     r['opts_bad'],r['cond_bad'],r['txt_reason'],r['cond_reason'],inpool))
    c.close()
    return data

def _worker(ch):
    return [inspect(x) for x in ch]

def main():
    data = load()
    print(f'七年级数学题量 {len(data)}；在池 {sum(1 for x in data if x[-1])}')
    nproc = min(16, mp.cpu_count())
    chunks = [data[i::nproc] for i in range(nproc)]
    with mp.Pool(nproc) as pool:
        parts = pool.map(_worker, chunks)
    results = [r for p in parts for r in p if r[5]]
    print('命中题数（去重）', len({r[0] for r in results}))

    by_bucket = defaultdict(list)
    for qid,rid,seq,qt,stem,hits in results:
        for b in hits: by_bucket[b].append((qid,rid,seq,qt,stem))

    os.makedirs(EXP, exist_ok=True)
    summ_fp = os.path.join(EXP, f'_r105_G7病害汇总_{TODAY}.csv')
    det_fp = os.path.join(EXP, f'_r105_G7病害明细_{TODAY}.csv')

    # 在池映射
    pool_ids = {x[0]: x[-1] for x in data}
    res_rid = {x[1] for x in data}

    with open(summ_fp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['桶码','名称','动作','命中题数','其中在池','涉及卷数','样例id(前5)'])
        for b in sorted(BUCKETS):
            lst = by_bucket.get(b, [])
            if not lst: continue
            name, act = BUCKETS[b]
            npool = sum(1 for x in lst if pool_ids.get(x[0]))
            nres = len({x[1] for x in lst})
            sample = ';'.join(str(x[0]) for x in lst[:5])
            w.writerow([b, name, act, len(lst), npool, nres, sample])
            print(f'  {b:22s} {act:6s} {len(lst):6d} 在池 {npool:5d} 卷 {nres:4d}')

    with open(det_fp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['题目id','资源id','seq','题型','在池','桶码','动作','题干摘要'])
        for qid,rid,seq,qt,stem,hits in sorted(results, key=lambda r:(r[1],r[2] or 0)):
            for b in hits:
                w.writerow([qid,rid,seq,qt,'是' if pool_ids.get(qid) else '否',b,BUCKETS[b][1],stem])
    print('\n汇总', summ_fp)
    print('明细', det_fp)

if __name__ == '__main__':
    main()
