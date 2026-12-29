# -*- coding: utf-8 -*-
"""扩样：随机 300 卷 × 每卷 2 页，跑吸附方案C，输出全部「改归属」明细供目视。
只读 PDF，不写库。"""
import sys, re, sqlite3, csv, random, json
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber
import review_kit as RK
import textkit

HAN = re.compile(u'[\u4e00-\u9fff]')
QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')
SUBNO = re.compile(u'^\\s*[（(]\\s*\\d{1,2}\\s*[）)]')
NUMONLY = re.compile(u'^\\s*[\\d\\s.,:：、\\-+*/=()（）]+$')

def clean(s):
    s = s or ''
    return ''.join(c for c in s if not (0xD800 <= ord(c) <= 0xDFFF))

def lines_of(page, g=None):
    out = []
    subs = [page] if not g else [
        page.crop((page.bbox[0], page.bbox[1], g, page.bbox[3])),
        page.crop((g, page.bbox[1], page.bbox[2], page.bbox[3]))]
    for col, sub in enumerate(subs):
        try:
            ls = [r for r in sub.extract_text_lines(x_tolerance=2, y_tolerance=4)
                  if (r['text'] or '').strip()]
        except Exception:
            ls = []
        for r in ls:
            r['col'] = col; r['sw'] = sub.width
        out.extend(ls)
    return out

def is_frag(r):
    t = (r['text'] or '').strip()
    return (not HAN.search(t)) and len(t) <= 14 and (r['x1'] - r['x0']) < 0.22 * (r.get('sw') or 600)

def analyse(ls, rid, pno):
    """返回该页吸附明细（含是否改归属）"""
    ls = [dict(r) for r in ls]
    srt = sorted(ls, key=lambda x: (x['col'], x['top']))
    def qget(idx):
        cur = None
        for i in range(0, idx + 1):
            m = QNO.match((srt[i]['text'] or '').strip())
            if m:
                cur = m.group(1)
        return cur
    out = []
    for i, R in enumerate(srt):
        t = (R['text'] or '').strip()
        if not is_frag(R):
            continue
        if QNO.match(t) or SUBNO.match(t):
            continue
        best = None
        for j, P in enumerate(srt):
            if P is R or P['col'] != R['col']:
                continue
            ov = min(R['bottom'], P['bottom']) - max(R['top'], P['top'])
            if ov <= 1.5:
                continue
            if not (R['x0'] >= P['x0'] - 3 and R['x1'] <= P['x1'] + 3):
                continue
            if best is None or ov > best[1]:
                best = (j, ov)
        if not best:
            continue
        j, ov = best
        P = srt[j]
        q_old = qget(i - 1); q_new = qget(j)
        changed = q_old != q_new
        if not changed:
            continue
        # 可疑度
        host_frag = is_frag(P)
        margin = min(R['x0'] - P['x0'], P['x1'] - R['x1'])
        kw = (P['x1'] - P['x0']) or 1
        ratio = (R['x1'] - R['x0']) / kw
        sus = []
        if host_frag: sus.append('宿主题也是碎片行')
        if len(t) <= 2: sus.append('极短')
        if NUMONLY.match(t): sus.append('纯数字符号')
        if q_old is None: sus.append('原归属无题号')
        if q_new is None: sus.append('新归属无题号')
        out.append(dict(rid=rid, page=pno, x0=round(R['x0'], 1), x1=round(R['x1'], 1),
                        top=round(R['top'], 1), bottom=round(R['bottom'], 1),
                        text=clean(t), host=clean((P['text'] or '').strip())[:60],
                        q_old=q_old, q_new=q_new, host_frag=int(host_frag),
                        margin=round(margin, 1), ratio=round(ratio, 2), ov=round(ov, 1),
                        sw=round(R.get('sw') or 0, 1),
                        prev=clean((srt[i - 1]['text'] if i else '') or '')[:50],
                        nxt=clean((srt[i + 1]['text'] if i + 1 < len(srt) else '') or '')[:50],
                        sus=';'.join(sus)))
    return out, len([1 for r in srt if is_frag(r)])

conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')
allr = [r[0] for r in conn.execute(
    "select id from resources where subject='数学' and parse_status='parsed' and question_count>0")]
random.seed(78)
RIDS = random.sample(allr, 300)
print('抽取卷数', len(RIDS))

det = []
npg = 0; nfrag = 0; nrec = 0; nchg = 0
fail = 0
for k, rid in enumerate(RIDS):
    try:
        pdf = RK.to_pdf(rid)
        with pdfplumber.open(pdf) as doc:
            np = len(doc.pages)
            pgs = random.sample(range(1, np + 1), min(2, np))
            for pno in pgs:
                page = doc.pages[pno - 1]
                g = textkit._gutter_x(page, min_words=20)
                ls0 = lines_of(page, g)
                if not ls0:
                    continue
                d, nf = analyse(ls0, rid, pno)
                npg += 1; nfrag += nf
                nrec += len(d)
                nchg += len(d)
                det.extend(d)
    except Exception as e:
        fail += 1
    if (k + 1) % 50 == 0:
        print('进度', k + 1, '页', npg, '改归属', len(det))

print('扫描页', npg, '失败卷', fail, '碎片行', nfrag, '改归属', len(det))
p = r'E:\jin\netclass\data\export\行切块吸附_扩样明细_20261212.csv'
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'page', 'x0', 'x1', 'top', 'bottom', '碎片文本', '宿主行文本', '原题号', '新题号',
                '宿主也是碎片', '左/右边距', '宽比', 'y重叠', '页宽', '上行文本', '下行文本', '可疑'])
    for d in det:
        w.writerow([d['rid'], d['page'], d['x0'], d['x1'], d['top'], d['bottom'], d['text'], d['host'],
                    d['q_old'], d['q_new'], d['host_frag'], d['margin'], d['ratio'], d['ov'], d['sw'],
                    d['prev'], d['nxt'], d['sus']])
print('明细 ->', p)
json.dump(det, open(r'E:\jin\netclass\data\export\_rows_expand_det.json', 'w', encoding='utf-8'), ensure_ascii=False)
