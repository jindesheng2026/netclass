# -*- coding: utf-8 -*-
u"""CM1 扫描：初中数学「答案卷」里的表格式答案可提取量（只读，不改库）"""
import os, sys, sqlite3, csv, datetime, argparse
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.stdout.reconfigure(encoding='utf-8')
import textkit, tbl_ans
DB = os.path.join(ROOT, 'data', 'app.db')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=120); c.row_factory = sqlite3.Row
    q = ("SELECT r.id,r.name,r.path,r.question_count,r.answer_count,r.ext FROM resources r "
         "WHERE r.subject='数学' AND r.grade IN ('七年级','八年级','九年级') "
         "AND r.parse_status='parsed' AND (r.name LIKE '%答案%' OR r.name LIKE '%参考%')")
    rows = c.execute(q).fetchall()
    if a.limit:
        rows = rows[:a.limit]
    print(u'待扫 %d 卷' % len(rows))
    out = []
    hit = nitem = 0
    for i, r in enumerate(rows, 1):
        try:
            lines, _ = textkit.extract_text_lines(r['path'], os.path.join('data', 'media', str(r['id'])), 'p%d' % r['id'])
        except Exception:
            continue
        grp = tbl_ans.table_answers(lines or [])
        cnt = sum(len(m) for _, m in grp)
        if cnt:
            hit += 1; nitem += cnt
            out.append((r['id'], r['name'], r['ext'], r['question_count'] or 0, r['answer_count'] or 0, len(grp), cnt))
        if i % 100 == 0:
            print(u'  %d/%d 命中卷 %d 项 %d' % (i, len(rows), hit, nitem))
    f = os.path.join(ROOT, 'data', 'export', 'CM1_表格式答案卷_%s.csv' % datetime.date.today().strftime('%Y%m%d'))
    with open(f, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh); w.writerow([u'rid', u'卷名', u'扩展名', u'库内题数', u'库内答案数', u'答案组数', u'可提取项'])
        w.writerows(out)
    print(u'\n扫 %d 卷：命中 %d 卷，可提取 %d 项 → %s' % (len(rows), hit, nitem, f))


if __name__ == '__main__':
    main()
