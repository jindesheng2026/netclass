# -*- coding: utf-8 -*-
u"""P1-OPT：直接在库内题干上切出内嵌选项（复用 parser._split_options 新逻辑，不重解析）"""
import os, sys, sqlite3, re, json, argparse, datetime
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
DB = os.path.join(ROOT, 'data', 'app.db')

HEADA = re.compile(u'[AＤ]\\s*(?:【IMG:[^】]*】\\s*){0,2}[.．、)）:：]') if False else None
A_START = re.compile(u'(?:^|\\n|[）)】：:．.])\\s*[AＡ]\\s*(?:【IMG:[^】]*】\\s*){0,2}[.．、)） :：]')


def head_of(stem):
    m = A_START.search(stem or u'')
    if not m:
        return None
    g = m.group(0)
    i = g.index(u'A') if u'A' in g else g.index(u'Ａ')
    head = (stem[:m.start() + i]).strip()
    # 原卷把答案「（C）」印在题干开头：剥掉
    head = re.sub(u'^\\s*[（(]\\s*[A-DＡ-Ｄ]\\s*[）)]\\s*', u'', head).strip()
    return head


LABCHK = re.compile(u'[A-DＡ-Ｄ]\\s*[.．]')
ANSN = re.compile(u'^[（(\\[【]?\\s*([A-DＡ-Ｄ])\\s*[）)\\]】]?$')


def norm_ans(a):
    a = re.sub(u'[\\s\\u3000.]', u'', a or u'')
    m = ANSN.match(a)
    if not m:
        return None
    ch = m.group(1)
    return {u'Ａ': u'A', u'Ｂ': u'B', u'Ｃ': u'C', u'Ｄ': u'D'}.get(ch, ch)


def ok_head(head):
    if not head or len(head) < 8:
        return False
    # 题干里还残留选项标签 → 说明切分点选错了段（本题选项与下一题选项混在一段），不切
    if LABCHK.search(head):
        return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', type=int, default=20)
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    import parser as P
    conn = sqlite3.connect(DB, timeout=90); conn.row_factory = sqlite3.Row
    q = ("SELECT id,resource_id,seq,stem,answer FROM questions "
         "WHERE pickable=1 AND (options IS NULL OR options IN ('','[]')) "
         "AND stem LIKE '%A%' AND stem LIKE '%B．%' AND stem LIKE '%C．%'")
    rows = conn.execute(q + " ORDER BY id", ()).fetchall()
    todo, shown = [], 0
    for r in rows:
        ans = norm_ans(r['answer'])
        if not ans:
            continue
        opts = P._split_options(r['stem'])
        if not opts or len(opts) < 3:
            continue
        head = head_of(r['stem'])
        if not ok_head(head):
            continue
        if any(LABCHK.search(o) for o in opts):
            continue
        todo.append((r['id'], r['resource_id'], head, opts, ans))
        if shown < a.dry:
            shown += 1
            print(u'#%s rid=%s ans=%s %d项' % (r['id'], r['resource_id'], r['answer'], len(opts)))
            print(u'   stem → %s' % head[:80].replace('\n', '⏎'))
            for i, o in enumerate(opts[:4]):
                print(u'     %s． %s' % ('ABCD'[i], o[:60]))
    print(u'\n可切 %d / 候选 %d' % (len(todo), len(rows)))
    if a.apply and todo:
        bak = '_p1opt_bak_%s' % datetime.date.today().strftime('%Y%m%d')
        conn.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, rid INT, old_stem TEXT, old_options TEXT, old_qtype TEXT, at TEXT)' % bak)
        now = datetime.datetime.now().isoformat(timespec='seconds')
        for qid, rid, head, opts, ans in todo:
            old = conn.execute('SELECT stem,qtype,answer FROM questions WHERE id=?', (qid,)).fetchone()
            conn.execute('INSERT OR REPLACE INTO %s(qid,rid,old_stem,old_options,old_qtype,at) VALUES(?,?,?,?,?,?)' % bak,
                         (qid, rid, old['stem'] or u'', u'[]', old['qtype'] or u'', now))
            conn.execute('UPDATE questions SET stem=?, options=?, qtype=?, answer=? WHERE id=?',
                         (head, json.dumps(opts, ensure_ascii=False), u'choice', ans, qid))
            conn.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                         (qid, rid, 'P1OPT', 'split_opt',
                          u'%d项 ans %s→%s' % (len(opts), old['answer'] or u'', ans), 2, now))
        conn.commit()
        print(u'已写库 %d 条，备份 %s' % (len(todo), bak))


if __name__ == '__main__':
    main()
