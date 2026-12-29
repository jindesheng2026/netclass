# -*- coding: utf-8 -*-
"""试点：生物联赛卷「题号|答案」表格回填（干跑，不入库）"""
import sys, sqlite3, re
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import textkit

RID = int(sys.argv[1]) if len(sys.argv) > 1 else 31535
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
r = con.execute('SELECT id,name,path FROM resources WHERE id=?', (RID,)).fetchone()
print('%s %s' % (RID, r['name'][:56]))

lines, _ = textkit.extract_text_lines(r['path'], r'E:\jin\netclass\data\media\_probe261', 'p%d' % RID)

# --- 解析「题号行 + 答案行」表：只在「参考答案」段后，且答案只认单字母 ---
start = 0
for i, t in enumerate(lines):
    if re.search(r'参考答案|答案\s*$|参考答案\s*[:：]?', (t or '').strip()):
        start = i
        break
print('答案段起始行', start)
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
print('答案表解析: %d 条  题号 %s..%s' % (len(ans), min(ans) if ans else '-', max(ans) if ans else '-'))
print('答案表前 12:', sorted(ans.items())[:12])
print('--- 原始表行（含 | 且长度<60 的连续 8 行）---')
n = 0
for t in lines:
    if t and '|' in t and len(t) < 60:
        print('   %r' % t)
        n += 1
        if n >= 8:
            break

# --- 对齐验证：库内 seq1..10 是否与原文题干顺序一致 ---
qs = [(q['seq'], (q['stem'] or '').strip(), q['qtype']) for q in
      con.execute('SELECT seq,stem,qtype FROM questions WHERE resource_id=? ORDER BY seq', (RID,))]
print('库内 %d 题' % len(qs))
body = [t for t in lines if t and len(t) > 8]
hit = 0
for seq, stem, qt in qs[:10]:
    key = re.sub(r'\s+', '', stem)[:10]
    same = any(key[:6] in re.sub(r'\s+', '', t) for t in body[:60])
    hit += 1 if same else 0
    print('  seq%-3d %-6s %r  原文命中=%s' % (seq, qt, stem[:34], same))
print('前 10 标题命中 %d/10' % hit)

# --- 干跑：会写入哪些 ---
will = [(seq, ans[seq], qt, stem[:30]) for seq, stem, qt in qs if seq in ans and qt in ('choice', 'multi')]
print('\n将回填 %d 条（choice/multi 且题号在答案表内）' % len(will))
for x in will[:5]:
    print('  seq%-3d 答案 %s  %s' % (x[0], x[1], x[3]))
