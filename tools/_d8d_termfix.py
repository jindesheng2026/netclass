import sqlite3, sys, json, io, time
sys.stdout.reconfigure(encoding='utf-8')
APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
# 专题卷从对应旧卷继承册次
OLD = {738897: 731430, 738898: 731439, 738899: 731478, 738900: 731463}
fix = []
for rid in list(range(738871, 738918)):
    r = c.execute('SELECT name, book_term FROM resources WHERE id=?', (rid,)).fetchone()
    if not r: continue
    nm, old = r['name'], (r['book_term'] or '').strip()
    if old: continue
    if '7上' in nm or '七上' in nm or '上学期' in nm:
        want = '上'
    elif '7下' in nm or '七下' in nm or '下学期' in nm:
        want = '下'
    else:
        o = OLD.get(rid)
        want = (c.execute('SELECT book_term FROM resources WHERE id=?', (o,)).fetchone() or [None])[0] if o else None
    if want: fix.append((rid, nm, old, want))
print('待补册次 %d 卷' % len(fix))
for x in fix: print('  %d %-42s %r -> %r' % (x[0], x[1][:42], x[2], x[3]))
if APPLY and fix:
    bk = r'E:\jin\netclass\data\backup\D8D_册次_%s.json' % time.strftime('%Y%m%d_%H%M%S')
    json.dump([{'id': x[0], 'new': x[3]} for x in fix], io.open(bk, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for x in fix:
        c.execute('UPDATE resources SET book_term=? WHERE id=?', (x[3], x[0]))
    c.commit()
    print('已写库，备份:', bk)
print('剩余空册次:', c.execute("SELECT COUNT(*) FROM resources WHERE id BETWEEN 738871 AND 738917 AND book_term=''").fetchone()[0])
