# -*- coding: utf-8 -*-
"""warn_clean.py —— /qc 上 analysis_mixed / stem_long 两类（只标不出池）的清理

A. analysis_mixed：解析中段出现「（易错）题型X」+ 后续别的题 → 在「题型X」前截断解析。
   截断后必须仍有 ≥40 字，否则不切（说明这词本来就是本题解析的一部分）。
B. stem_long：题干吞进了后续题（出现「（二）阅读下面选文，完成 13-16 题」或行首
   新题号）→ 在第一个「下一题起点」处截断题干；截断后 <1200 字则清 stem_long。

所有改动备份进 _warn_bak(qid, field, old_len, old, at)，可整表回滚。

  python tools/warn_clean.py            # dry
  python tools/warn_clean.py --apply
"""
import argparse, datetime, re, sqlite3

DB = r"E:\jin\netclass\data\app.db"
NOW = datetime.datetime.now().isoformat(timespec='seconds')

RE_TYPE = re.compile(r'(?:易错)?题型\s*[一二三四五六七八九十]+')
# 题干里的「下一题起点」
RE_HEAD = re.compile(r'(?:【[^】]{1,20}】\s*)*[（(][一二三四五六七八九十]+[）)]\s*(?:阅读|材料|回答)')
RE_RANGE = re.compile(r'完成\s*\d+\s*[-—~－]\s*\d+\s*题')
RE_NUM = re.compile(r'(?:^|\n|\s)(\d{1,2})\s*[．.、]\s*(?=[\u4e00-\u9fffA-Za-z（(])')


def cut_stem(stem, seq):
    """返回 (新题干, 说明) 或 (None, '')"""
    if not stem:
        return None, ''
    cand = []
    for m in RE_HEAD.finditer(stem):
        if m.start() >= 30:
            cand.append(m.start())
    for m in RE_RANGE.finditer(stem):
        if m.start() >= 30:
            cand.append(m.start())
    for m in RE_NUM.finditer(stem):
        try:
            n = int(m.group(1))
        except Exception:
            continue
        if isinstance(seq, int) and n <= seq:
            continue
        # 题号必须大于 seq 且位置靠后
        if m.start() >= len(stem) * 0.15:
            cand.append(m.start())
    if not cand:
        return None, ''
    p = min(cand)
    new = stem[:p].rstrip()
    if len(re.sub(r'\s+', '', new)) < 60:
        return None, ''
    return new, '在 %d 字处截断（原 %d 字）' % (p, len(stem))


def cut_analysis(a):
    m = RE_TYPE.search(a or '')
    if not m or m.start() < 40:
        return None, ''
    new = (a or '')[:m.start()].rstrip()
    if len(new) < 40:
        return None, ''
    return new, '在 %d 字处截断（原 %d 字）' % (m.start(), len(a))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--only', default='', help='analysis / stem')
    a = ap.parse_args()
    con = sqlite3.connect(DB, timeout=120)
    con.execute("PRAGMA busy_timeout=300000")
    if a.apply:
        con.execute("""create table if not exists _warn_bak
                       (qid integer, field text, old_len integer, old text, at text)""")
        con.commit()

    # ---- A analysis_mixed ----
    ok = []
    if a.only in ('', 'analysis'):
        rows = con.execute("""select f.qid,q.seq,q.analysis from quality_flags f join questions q on q.id=f.qid
          where f.flag='analysis_mixed' and f.active=1""").fetchall()
        print('analysis_mixed', len(rows))
        for qid, seq, an in rows:
            new, note = cut_analysis(an)
            if new:
                ok.append((qid, an, new, note))
        print('  可截断', len(ok))
        for x in ok[:3]:
            print('   题', x[0], x[3], '| 尾巴:', x[2][-40:].replace('\n', ' '))

    # ---- B stem_long ----
    ok2 = []
    if a.only in ('', 'stem'):
        rows2 = con.execute("""select f.qid,q.seq,q.stem from quality_flags f join questions q on q.id=f.qid
          where f.flag='stem_long' and f.active=1""").fetchall()
        print('stem_long', len(rows2))
        for qid, seq, st in rows2:
            new, note = cut_stem(st or '', seq)
            if new:
                ok2.append((qid, st, new, note))
        print('  可截断', len(ok2))
        for x in ok2[:3]:
            print('   题', x[0], x[3], '| 尾巴:', x[2][-50:].replace('\n', ' '))

    if not a.apply:
        print('（dry run，加 --apply）')
        return

    n = 0
    for qid, old, new, note in ok:
        con.execute("insert into _warn_bak values (?,?,?,?,?)", (qid, 'analysis', len(old), old, NOW))
        con.execute("update questions set analysis=? where id=?", (new, qid))
        con.execute("update quality_flags set active=0 where qid=? and flag='analysis_mixed'", (qid,))
        con.execute("insert into q_review_log (qid,rid,code,action,detail,at) "
                    "values (?,NULL,'ORIGCHK','warn_fix',?,?)", (qid, 'analysis_mixed 截断 ' + note, NOW))
        n += 1
    for qid, old, new, note in ok2:
        con.execute("insert into _warn_bak values (?,?,?,?,?)", (qid, 'stem', len(old), old, NOW))
        con.execute("update questions set stem=? where id=?", (new, qid))
        if len(re.sub(r'\s+', '', new)) <= 1200:
            con.execute("update quality_flags set active=0 where qid=? and flag='stem_long'", (qid,))
        con.execute("insert into q_review_log (qid,rid,code,action,detail,at) "
                    "values (?,NULL,'ORIGCHK','warn_fix',?,?)", (qid, 'stem_long 截断 ' + note, NOW))
        n += 1
    con.commit()
    print('已处理', n, '题')
    for f in ('analysis_mixed', 'stem_long'):
        print(f, 'active 剩', con.execute("select count(*) from quality_flags where flag=? and active=1",
                                         (f,)).fetchone()[0])
    print('在池', con.execute("select sum(pickable) from questions").fetchone()[0])
    print('在池带sev1', con.execute("""select count(*) from quality_flags f join questions q on q.id=f.qid
                                       where f.active=1 and f.sev=1 and q.pickable=1""").fetchone()[0])
    con.close()


if __name__ == '__main__':
    main()