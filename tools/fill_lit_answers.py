# -*- coding: utf-8 -*-
"""把「答案卷/解析卷」里的答案按题号回填到对应的「空白卷」题目上。

用法: python tools/fill_lit_answers.py <答案卷id> <空白卷id> [--dry]
只改 answer / has_answer 字段，不动题号，不影响组卷引用。
"""
import os, re, sys, sqlite3

ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
import textkit

NUM = re.compile(r'^\s*(\d{1,2})\s*[．.、]\s*(.*)$')


def build_map(path, tmp):
    lines, _ = textkit.extract_text_lines(path, tmp, 'pk')
    out, cur, buf = {}, None, []
    for ln in lines:
        m = NUM.match(ln)
        if m and 1 <= int(m.group(1)) <= 60:
            if cur is not None:
                out[cur] = '\n'.join(x for x in buf if x).strip()
            cur = int(m.group(1)); buf = [m.group(2).strip()]
        elif cur is not None and ln.strip():
            buf.append(ln.strip())
    if cur is not None:
        out[cur] = '\n'.join(x for x in buf if x).strip()
    return out


def main():
    aid, bid = int(sys.argv[1]), int(sys.argv[2])
    dry = '--dry' in sys.argv
    db = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
    db.row_factory = sqlite3.Row
    a = db.execute('SELECT path,name FROM resources WHERE id=?', (aid,)).fetchone()
    b = db.execute('SELECT path,name FROM resources WHERE id=?', (bid,)).fetchone()
    tmp = os.path.join(ROOT, 'data', '_peek', 'fill%d' % aid)
    os.makedirs(tmp, exist_ok=True)
    amap = build_map(a['path'], tmp)
    print('答案卷 %s：切出 %d 条答案（题号 %s）' % (aid, len(amap), ','.join(map(str, sorted(amap)))))
    print('空白卷 %s：%s' % (bid, b['name'][:40]))
    qs = db.execute('SELECT seq,answer FROM questions WHERE resource_id=? ORDER BY seq', (bid,)).fetchall()
    hit, miss, up = 0, [], []
    for q in qs:
        ans = amap.get(q['seq'], '').strip()
        if not ans:
            miss.append(q['seq']); continue
        if len(ans) > 2000:
            ans = ans[:2000]
        hit += 1
        up.append((ans, q['seq']))
        if dry:
            print('  题%-3d %s' % (q['seq'], ans.replace('\n', ' / ')[:60]))
    print('可回填 %d/%d 题，缺答案题号: %s' % (hit, len(qs), ','.join(map(str, miss)) or '无'))
    if up and not dry:
        db.executemany('UPDATE questions SET answer=?, has_answer=1 WHERE resource_id=? AND seq=?',
                       [(x, bid, s) for x, s in up])
        db.execute("""UPDATE resources SET answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND COALESCE(answer,'')<>''),
                      parse_status='parsed' WHERE id=?""", (bid, bid))
        db.commit()
        n = db.execute("SELECT answer_count,question_count FROM resources WHERE id=?", (bid,)).fetchone()
        print('已写入 空白卷 answer_count=%d / question_count=%d' % (n[0], n[1]))


if __name__ == '__main__':
    main()
