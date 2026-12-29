# -*- coding: utf-8 -*-
r"""扫描件整卷 OCR 解析试点（v2）：页 → 行 → 切题 → 元数据（版本/年级/题型）→ JSON

只产 OCR 候选（不改库、不回写 stem/answer）。修 v1 的四个坑：
  1) 说明段「1.答题前…」被当成题号 → preamble 模式跳过
  2) 水印行（ID:xxx / 关注获取 / 初中生 / 试卷第N页共M页）混入题干 → 过滤
  3) 答案区标题「数学试卷（答案）」没认出来 → 放宽
  4) 卷面自称「本大题共8小题」→ 与切出题数比对，作为自动一致性指标
"""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocr_page

ROOT = r'E:\jin\netclass'
CACHE = os.path.join(ROOT, 'data', '_ocrpage_cache.jsonl')
OUTDIR = os.path.join(ROOT, 'data', 'export', 'ocr试点')
os.makedirs(OUTDIR, exist_ok=True)

RE_QNUM = re.compile(r'^\s*(\d{1,2})\s*[．.、]\s*')
RE_SECTION = re.compile(r'^\s*(?:[一二三四五六七八九十]?\s*[、.．]?\s*)?(选择题|填空题|解答题|计算题|判断题|作图题|综合题|应用题|单选题|多选题)')
RE_SECT_KW = re.compile(r'(选择题|填空题|解答题|计算题|判断题|作图题|综合题|应用题)')
RE_DECL = re.compile(r'[（(]?本大题共\s*(\d{1,2})\s*(?:小)?题')
RE_PREAMBLE = re.compile(r'^\s*(说明|注意事项|考试须知|考生须知)\s*[：:]')
RE_PART = re.compile(r'第[一二三四三]部分|^\s*[一二三四五六七八九十]\s*[、.．]')
RE_ANSHEAD = re.compile(r'[(（]\s*答案\s*[)）]|参考答案|答案与解析|答案及解析|答案部分')
RE_WATERMARK = re.compile(r'(ID\s*[:：]|关注获取|更多资料|初中生|高中生|小学|第\s*\d+\s*页|共\s*\d+\s*页|试卷第|sh[ae]n|shenzhen|\bwww\.|\.com|公众号|题库)')
RE_TBLROW = re.compile(r'^题\s*号$')

VER_MAP = [('人教', '人教版'), ('北师', '北师大版'), ('苏教', '苏教版'), ('沪教', '沪教版'),
           ('华师', '华师大版'), ('湘教', '湘教版'), ('浙教', '浙教版'), ('青岛', '青岛版'),
           ('冀教', '冀教版'), ('鲁教', '鲁教版'), ('西师', '西师版')]
GRADE_KW = [('初一年级', '七年级'), ('初二年级', '八年级'), ('初三年级', '九年级'),
            ('初一', '七年级'), ('初二', '八年级'), ('初三', '九年级'),
            ('高一年级', '高一'), ('高二年级', '高二'), ('高三年级', '高三'),
            ('高一', '高一'), ('高二', '高二'), ('高三', '高三'),
            ('七年级', '七年级'), ('八年级', '八年级'), ('九年级', '九年级'),
            ('一年级', '一年级'), ('二年级', '二年级'), ('三年级', '三年级'), ('四年级', '四年级'),
            ('五年级', '五年级'), ('六年级', '六年级')]

_mem = None


def cache_load():
    global _mem
    if _mem is not None:
        return _mem
    _mem = {}
    if os.path.exists(CACHE):
        with open(CACHE, encoding='utf-8') as f:
            for line in f:
                try:
                    d = json.loads(line)
                    _mem[d['k']] = d
                except Exception:
                    pass
    return _mem


def ocr_pages(path, pages=None, zoom=1.8, split_cols=True):
    st = os.stat(path)
    key0 = 'v3|%s|%d|%d|%.1f|%d' % (path, st.st_size, int(st.st_mtime), zoom, 1 if split_cols else 0)
    c = cache_load()
    import pymupdf
    doc = pymupdf.open(path)
    n = len(doc)
    doc.close()
    want = list(pages) if pages is not None else list(range(n))
    out = []
    for pg in want:
        k = key0 + '|p%d' % pg
        if k in c:
            rec = c[k]
            if isinstance(rec, dict) and rec.get('items'):
                lines, gutter = ocr_page.lines_from_items(rec['items'], split_cols=split_cols)
                rec = dict(lines=lines, items=rec['items'], gutter=gutter)
            elif isinstance(rec, dict):
                rec = dict(lines=rec.get('lines', []), items=rec.get('items', []), gutter=rec.get('gutter'))
            else:
                rec = dict(lines=rec, items=[], gutter=None)
            out.append((pg, rec))
            continue
        t = time.time()
        png = ocr_page.render_page(path, pg, zoom)
        lines, items, gutter = ocr_page.page_lines(png, split_cols=split_cols)
        rec = dict(lines=lines, items=items, gutter=gutter)
        c[k] = rec
        with open(CACHE, 'a', encoding='utf-8') as f:
            f.write(json.dumps(dict(k=k, **rec), ensure_ascii=False) + '\n')
        out.append((pg, rec))
        print('    p%d %d行%s %.1fs' % (pg, len(lines), ' 双栏' if gutter else '', time.time() - t), flush=True)
    return out


def detect_meta(name, path, fulltext):
    ver, grade = '', ''
    hay = (name or '') + ' ' + (path or '')
    for kw, v in VER_MAP:
        if kw in hay:
            ver = v
            break
    if not ver:
        for kw, v in VER_MAP:
            if kw in fulltext[:3000]:
                ver = v
                break
    for kw, g in GRADE_KW:
        if kw in hay:
            grade = g
            break
    if not grade:
        head = fulltext[:1200]
        for kw, g in GRADE_KW:
            if kw in head:
                grade = g
                break
    if not grade:
        m = re.search(r'([七八九])\s*[上下]', hay)
        if m:
            grade = {'七': '七年级', '八': '八年级', '九': '九年级'}[m.group(1)]
    return ver, grade


def build_paper(rec, zoom=1.8, max_pages=None):
    pages = ocr_pages(rec['path'], max_pages, zoom)
    allrows = []
    for pg, rec_pg in pages:
        lines = rec_pg['lines'] if isinstance(rec_pg, dict) else rec_pg
        for l in lines:
            allrows.append(dict(pg=pg, col=l.get('col', 0), y=l['y'],
                                text=l['text'].strip(), conf=l['conf']))
    # 双栏：整页先读左栏再读右栏（阅读顺序），单栏：按 y
    allrows.sort(key=lambda d: (d['pg'], d['col'], d['y']))
    full = '\n'.join(r['text'] for r in allrows)
    ver, grade = detect_meta(rec['name'], rec['path'], full)

    stems, answers = [], []
    seq, sect, cur, ans_mode, preamble = 0, '', None, False, False
    decl = {}          # 段名 -> 声明题数
    marks = []         # 段标题位置 (pg,col,y,段名)，用于按坐标纠正题型
    dropped = 0
    for r in allrows:
        t = r['text']
        if not t:
            continue
        if RE_WATERMARK.search(t) and len(t) < 40:
            dropped += 1
            continue
        if RE_PREAMBLE.match(t):
            preamble = True
            continue
        if RE_ANSHEAD.search(t) and len(t) < 60:
            ans_mode, cur, seq = True, None, 0
            continue
        if RE_TBLROW.match(t):
            cur = None
            continue
        msec = RE_SECTION.match(t)
        if msec and len(t) < 120 and (RE_DECL.search(t) or '小题' in t or '每题' in t or msec.start() == 0 and len(t) < 40 or '部分' in t):
            sect = msec.group(1)
            preamble = False
            cur = None
            marks.append((r['pg'], r['col'], r['y'], sect))
            md = RE_DECL.search(t)
            if md:
                decl[sect] = int(md.group(1))
            # 段头后面紧跟题号（「一、选择题…1．下列」合并成一行）时，把尾巴当续行处理
            tail = t[msec.end():]
            mt = RE_QNUM.match(tail)
            if mt and int(mt.group(1)) <= 3:
                seq = int(mt.group(1))
                cur = dict(seq=seq, pg=r['pg'], qtype=sect, lines=[tail[mt.end():]], confs=[r['conf']])
                stems.append(cur)
            continue
        if RE_SECT_KW.search(t) and len(t) < 80:
            # 「一、」被 OCR 漏识时，也能认出这是段标题
            sect = RE_SECT_KW.search(t).group(1)
            preamble = False
            cur = None
            marks.append((r['pg'], r['col'], r['y'], sect))
            mdd = RE_DECL.search(t)
            if mdd:
                decl[sect] = int(mdd.group(1))
            continue
        if RE_PART.match(t) and len(t) < 30:
            preamble = False
        m = RE_QNUM.match(t)
        if m:
            num = int(m.group(1))
            if preamble:
                continue
            nxt = (num == seq + 1) or (seq == 0 and num <= 3) or (num > seq and num - seq <= 3)
            if nxt:
                seq = num
                cur = dict(seq=num, pg=r['pg'], col=r['col'], y=r['y'],
                           qtype=('ANSWER' if ans_mode else sect),
                           lines=[t[m.end():]], confs=[r['conf']])
                (answers if ans_mode else stems).append(cur)
                continue
            if ans_mode and answers and num <= answers[-1]['seq']:
                cur = None      # 答案表里的重复题号，不新建
                continue
            if ans_mode and (not answers or num > answers[-1]['seq']):
                seq = num
                cur = dict(seq=num, pg=r['pg'], col=r['col'], y=r['y'], qtype='ANSWER',
                           lines=[t[m.end():]], confs=[r['conf']])
                answers.append(cur)
                continue
            if not ans_mode and cur is not None and num < seq:
                cur['lines'].append(t)   # 选项里的「1.」误命中，当续行
                cur['confs'].append(r['conf'])
                continue
        if cur is not None:
            cur['lines'].append(t)
            cur['confs'].append(r['conf'])

    from collections import Counter
    # 题型按坐标纠正：取该题位置之前最近的段标题
    if marks:
        for q in stems:
            pos = (q.get('pg', 0), q.get('col', 0), q.get('y', 0))
            best = None
            for mk in marks:
                if (mk[0], mk[1], mk[2]) <= pos:
                    best = mk[3]
                else:
                    break
            if best:
                q['qtype'] = best
    res = dict(id=rec['id'], name=rec['name'], path=rec['path'], pages=rec['pages'],
               ocr_pages=len(pages), edition=ver, grade=grade, db_grade=rec.get('grade') or '',
               db_status=rec.get('st') or '', n_stem=len(stems), n_ans=len(answers),
               char_len=len('\n'.join(l for q in stems for l in q['lines'])),
               qtypes=dict(Counter(q['qtype'] or '未分段' for q in stems)),
               declared=decl, dropped_lines=dropped, questions=[], ans=[])

    nums = [q['seq'] for q in stems]
    res['seq_max'] = max(nums) if nums else 0
    res['seq_gaps'] = [i for i in range(1, (max(nums) if nums else 0) + 1) if i not in nums]
    res['decl_total'] = sum(decl.values()) if decl else None

    for q in stems:
        txt = '\n'.join(q['lines']).strip()
        res['questions'].append(dict(seq=q['seq'], page=q['pg'] + 1, qtype=q['qtype'],
                                     conf=round(sum(q['confs']) / len(q['confs']), 3),
                                     stem=txt[:800]))
    for q in answers:
        res['ans'].append(dict(seq=q['seq'], page=q['pg'] + 1,
                               conf=round(sum(q['confs']) / len(q['confs']), 3),
                               text='\n'.join(q['lines']).strip()[:500]))
    fn = os.path.join(OUTDIR, '卷%s.json' % rec['id'])
    with open(fn, 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res


if __name__ == '__main__':
    d = json.load(open(os.path.join(ROOT, 'data', 'export', '数学扫描件_全库.json'), encoding='utf-8'))
    byid = {x['id']: x for x in d['scan'] + d['weak']}
    ids = [int(x) for x in sys.argv[1:]] or [2757]
    for rid in ids:
        rec = byid.get(rid)
        if not rec:
            print('缺', rid)
            continue
        t = time.time()
        r = build_paper(rec)
        print('卷%d %s | %d页 OCR%d题 答案%d 声明%s 缺号%s 版本%s 年级%s 水印%d %.0fs' % (
            rid, (rec['name'] or '')[:30], r['ocr_pages'], r['n_stem'], r['n_ans'],
            r['decl_total'], r['seq_gaps'][:6], r['edition'] or '-', r['grade'] or '-',
            r['dropped_lines'], time.time() - t))
