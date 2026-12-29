# -*- coding: utf-8 -*-
"""试点 v2：生物联赛卷答案表回填（全量对齐校验 + 可选写入）"""
import sys, sqlite3, re
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import textkit

RID = int(sys.argv[1]) if len(sys.argv) > 1 else 31535
APPLY = '--apply' in sys.argv
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
r = con.execute('SELECT id,name,path FROM resources WHERE id=?', (RID,)).fetchone()
print('%s %s' % (RID, r['name'][:56]))

lines, _ = textkit.extract_text_lines(r['path'], r'E:\jin\netclass\data\media\_probe261', 'p%d' % RID)
start = 0
for i, t in enumerate(lines):
    if re.search(r'参考答案', (t or '')):
        start = i
        break
ans = {}
i = start
while i < len(lines) - 1:
    a = [t.strip() for t in re.split(r'\|', lines[i] or '')]
    b = [t.strip() for t in re.split(r'\|', lines[i + 1] or '')]
    if (a and b and len(a) == len(b) == sum(1 for t in a if t)
            and all(re.fullmatch(r'\d{1,3}', t) for t in a if t)
            and all(re.fullmatch(r'[A-D]', t) for t in b if t)):
        for k, v in zip(a, b):
            if k and v and int(k) not in ans:
                ans[int(k)] = v
        i += 2
    else:
        i += 1
print('答案表 %d 条（题号 %d..%d）' % (len(ans), min(ans), max(ans)))

qs = [dict(x) for x in con.execute(
    'SELECT id,seq,stem,qtype FROM questions WHERE resource_id=? ORDER BY seq', (RID,))]
body = [re.sub(r'\s+', '', t) for t in lines if t and len(t) > 8]
bodytxt = '\n'.join(body)
miss = []
for q in qs:
    key = re.sub(r'\s+', '', (q['stem'] or ''))[:8]
    ok = bool(key) and key in bodytxt
    if not ok:
        miss.append(q['seq'])
print('题干在原文命中 %d/%d；未命中 %s' % (len(qs) - len(miss), len(qs), miss[:12]))

will = [q for q in qs if q['seq'] in ans and q['qtype'] in ('choice', 'multi') and not (q['stem'] or '').startswith('（题干缺失')]
print('拟回填 %d 条' % len(will))
for q in will[:3] + will[-3:]:
    print('  seq%-3d 答案%s  %s' % (q['seq'], ans[q['seq']], (q['stem'] or '')[:40]))

if APPLY:
    for q in will:
        con.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?', (ans[q['seq']], q['id']))
    con.execute("""UPDATE resources SET answer_count=(
        SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""", (RID, RID))
    con.commit()
    n = con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1', (RID,)).fetchone()[0]
    print('已写入；该卷 has_answer=1 共 %d 条' % n)
else:
    print('（dry run，加 --apply 写入）')
