# -*- coding: utf-8 -*-
"""数学「答案率<20%」卷出池（全无答案可补 → 退出抽题池）。

口径：subject=数学、非答案卷、非重复、question_count>=5、
      在池题>=5、在池答案率<20%。
分层记录：A 全无答案+src_noans / B 全无答案未标源 / C 部分有答案(0~20%)。
只改 questions.pickable=0，其余字段不动；整行备份到 _math_noans_pool_bak。

用法：python _math_noans_out.py            # dry
      python _math_noans_out.py --apply    # 执行
"""
import os, re, sys, csv, json, sqlite3, argparse, collections

ROOT = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(ROOT, 'data', 'app.db')
OUT = os.path.join(ROOT, 'data', 'export', u'数学无答案卷出池台账_20261212.csv')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--ratio', type=float, default=0.2)
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=300)
    c.row_factory = sqlite3.Row
    st = {}
    for r in c.execute("SELECT resource_id rid,COUNT(*) qc,SUM(CASE WHEN LENGTH(TRIM(COALESCE(answer,'')))>0 THEN 1 ELSE 0 END) ac FROM questions WHERE pickable=1 GROUP BY resource_id"):
        st[r['rid']] = (r['qc'], r['ac'] or 0)
    rows = [r for r in c.execute("SELECT id,name,question_count,answer_count,src_noans FROM resources WHERE subject='数学' AND COALESCE(is_answer_key,0)=0 AND COALESCE(dup_of,0)=0 AND question_count>=5")]
    todo = [r for r in rows if st.get(r['id']) and st[r['id']][0] >= 5 and st[r['id']][1] / float(st[r['id']][0]) < a.ratio]
    def bucket(r):
        qc, ac = st[r['id']]
        if ac == 0 and r['src_noans']:
            return u'A_全无答案+源无答案'
        if ac == 0:
            return u'B_全无答案'
        return u'C_部分有答案'
    bv, bt = collections.Counter(), collections.Counter()
    for r in todo:
        b = bucket(r); bv[b] += 1; bt[b] += st[r['id']][0]
    nq = sum(st[r['id']][0] for r in todo)
    print(u'待出池 %d 卷 / %d 题' % (len(todo), nq))
    for b in sorted(bv):
        print(u'  %s: %d 卷 %d 题' % (b, bv[b], bt[b]))
    before = c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
    print(u'在池 before %d → after %d' % (before, before - nq))
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow([u'卷ID', u'卷名', u'学科', u'分层', u'在池题数', u'有答案数', u'命名特征'])
        for r in todo:
            qc, ac = st[r['id']]
            w.writerow([r['id'], r['name'][:70], u'数学', bucket(r), qc, ac,
                        u'学生版/无答案' if re.search(u'学生版|无答案|原卷|空白', r['name'] or '') else u''])
    print(u'台账 -> %s' % OUT)
    if not a.apply:
        print(u'(dry run，未写库)')
        return
    c.execute("DROP TABLE IF EXISTS _math_noans_vols")
    c.execute("CREATE TABLE _math_noans_vols(rid INTEGER PRIMARY KEY)")
    c.executemany("INSERT OR IGNORE INTO _math_noans_vols(rid) VALUES(?)", [(r['id'],) for r in todo])
    c.commit()
    c.execute("DROP TABLE IF EXISTS _math_noans_pool_bak")
    c.execute("CREATE TABLE _math_noans_pool_bak AS SELECT * FROM questions WHERE 0")
    c.execute("INSERT INTO _math_noans_pool_bak SELECT * FROM questions WHERE pickable=1 AND resource_id IN (SELECT rid FROM _math_noans_vols)")
    nb = c.execute("SELECT COUNT(*) FROM _math_noans_pool_bak").fetchone()[0]
    c.commit()
    print(u'备份 _math_noans_pool_bak: %d 行' % nb)
    cur = c.execute("UPDATE questions SET pickable=0 WHERE pickable=1 AND resource_id IN (SELECT rid FROM _math_noans_vols)")
    c.commit()
    print(u'已出池 %d 条' % (cur.rowcount or 0))
    after = c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
    print(u'在池 after %d' % after)
    c.execute("VACUUM") if False else None


if __name__ == '__main__':
    main()
