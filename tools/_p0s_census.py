# -*- coding: utf-8 -*-
u"""P0 普查：文本里到底有没有答案，库内抽到没有"""
import os, sys, sqlite3, re, csv
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
conn = sqlite3.connect(r'data/app.db', timeout=90); conn.row_factory = sqlite3.Row
rids = [x[0] for x in conn.execute(
    'SELECT resource_id,count(*) c FROM questions WHERE has_answer=0 AND pickable=1 '
    'GROUP BY resource_id HAVING c>=10 ORDER BY c DESC LIMIT ?', (N,)).fetchall()]
HEAD = re.compile(u'(参考答案|答案与解析|答案及解析|【答案】|答案解析)')
KEY = re.compile(u'(\\d{1,3})\\s*[.．、]\\s*([A-D])(?![A-Za-z])')
rows = []
for rid in rids:
    r = conn.execute('SELECT id,name,path,subject,category FROM resources WHERE id=?', (rid,)).fetchone()
    media = os.path.join(ROOT, 'data', 'media', str(rid))
    os.makedirs(media, exist_ok=True)
    try:
        lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
    except Exception as e:
        rows.append([rid, r['name'][:40], 'ERR', 0, 0, 0, 0, 0])
        print(u'%-7d ERR %s' % (rid, e)); continue
    nline = len(lines)
    has_head = sum(1 for x in lines if HEAD.search(x))
    n_key = sum(1 for x in lines if len(KEY.findall(x)) >= 3)
    qn, qa = conn.execute('SELECT count(*), sum(has_answer) FROM questions WHERE resource_id=?', (rid,)).fetchone()
    kind = u'标题' if has_head else (u'紧凑块' if n_key else u'无')
    rows.append([rid, (r['name'] or u'')[:40], kind, has_head, n_key, qn or 0, qa or 0, nline])
    print(u'%-7d 行%-5d 答案标题%-2d 紧凑块%-3d 库题%-4d 有答案%-4d %s' % (
        rid, nline, has_head, n_key, qn or 0, qa or 0, (r['name'] or u'')[:30]))
out = os.path.join(ROOT, 'data', 'export', 'P0_答案普查_20261211.csv')
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['rid', '卷名', '文本答案形态', '标题行数', '紧凑块行数', '库内题数', '库内有答案', '提取行数'])
    w.writerows(rows)
print(u'\n写出 %s' % out)
