# -*- coding: utf-8 -*-
"""卷 731505：按解析版题号回填 24 题的答案与解析（清洗页眉/乱码/上标），并摘掉错挂图标记"""
import re, sqlite3, pymupdf, json, time, os

PDF = r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\华师（数学）\【华师】七上数学一课一练-新版\3.2.2 由视图到立体图形（分层练习）.pdf'
DB = r'E:\jin\netclass\data\app.db'
BAK = r'E:\jin\netclass\data\backup\卷731505_答案解析_%s.json' % time.strftime('%Y%m%d_%H%M%S')

HDR = re.compile(r'(（\s*学生版\s*）|（\s*解析版\s*）|第\s*\d+\s*页\s*共\s*\d+\s*页|微信公众号[:：]|瑾言教育资料库)')

def clean(t):
    out = []
    for ln in (t or '').split('\n'):
        if HDR.search(ln):
            continue
        out.append(ln)
    t = ' '.join(out)
    t = t.replace('\ufffd', ' ').replace('\uFFFD', ' ')
    t = t.replace(' cm2', ' cm²').replace(' cm3', ' cm³')
    t = re.sub(r'(?<=[0-9])cm2', 'cm²', t)
    t = re.sub(r'(?<=[0-9])cm3', 'cm³', t)
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r' +', ' ', t).strip()
    return t

doc = pymupdf.open(PDF)
FULL = '\n'.join(doc[i].get_text('text') for i in range(9, len(doc)))
SPLIT = re.compile(r'\n\s*(\d{1,2})[．.][ ]?(?=[^0-9])')
marks = [(m.start(), int(m.group(1))) for m in SPLIT.finditer(FULL)]
blocks = {}
for k, (pos, num) in enumerate(marks):
    end = marks[k + 1][0] if k + 1 < len(marks) else len(FULL)
    blocks.setdefault(num, FULL[pos:end])

def pick(txt):
    a = re.search(r'【答案】\s*(.*?)(?=【分析】|【详解】|【点睛】|$)', txt, re.S)
    ana = re.search(r'【分析】\s*(.*?)(?=(?:【详解】|【点睛】|【答案】|$))', txt, re.S)
    det = re.search(r'【详解】\s*(.*?)(?=(?:【点睛】|【答案】|【分析】|$))', txt, re.S)
    d = re.search(r'【点睛】\s*(.*?)(?=(?:【详解】|【答案】|【分析】|$))', txt, re.S)
    return [(a.group(1) if a else ''), (ana.group(1) if ana else ''),
            (det.group(1) if det else ''), (d.group(1) if d else '')]

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
rows = con.execute("SELECT id, seq, answer, analysis FROM questions WHERE resource_id=731505 ORDER BY seq").fetchall()

IMG = re.compile(r'【IMG:[^】]+】')
plan, bak = [], []
for r in rows:
    b = blocks.get(r['seq'])
    if not b:
        continue
    ans, ana_t, det_t, dian = pick(b)
    new_ans = clean(ans)
    parts = [clean(x) for x in (ana_t, det_t, dian) if x]
    new_ana = clean(' '.join(parts))
    new_ana = IMG.sub('', new_ana)
    new_ana = re.sub(r'\s{2,}', ' ', new_ana).strip()
    if not new_ans and not new_ana:
        continue
    plan.append((r['id'], new_ans, new_ana))
    bak.append({'qid': r['id'], 'seq': r['seq'],
                'old_answer': r['answer'] or '', 'old_analysis': r['analysis'] or '',
                'new_answer': new_ans, 'new_analysis': new_ana})

print('待回填', len(plan), '题')
with open(BAK, 'w', encoding='utf-8') as f:
    json.dump(bak, f, ensure_ascii=False, indent=1)
print('备份', BAK)

for qid, ans, ana in plan:
    con.execute('UPDATE questions SET answer=?, analysis=? WHERE id=?', (ans, ana, qid))
con.commit()
print('已写库', len(plan))

for r in con.execute("SELECT id, seq, answer, analysis FROM questions WHERE resource_id=731505 AND seq<=6 ORDER BY seq"):
    print('\n#%s' % r['id'])
    print('  答案:', (r['answer'] or '')[:80])
    print('  解析:', (r['analysis'] or '')[:110])
