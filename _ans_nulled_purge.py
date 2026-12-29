# -*- coding: utf-8 -*-
"""answer_nulled 恢复后的二次净化：答案里粘了题干的，裁掉题干留实质；只剩题干的回退为空并恢复 flag。
用法: python _ans_nulled_purge.py [--apply]
"""
import argparse, re, sqlite3, sys

DB = r'E:\jin\netclass\data\app.db'


def FLAT(x):
    return re.sub(u'[\\s\\u3000]', '', x or '')


def skin(x):
    x = FLAT(x)
    x = re.sub(u'【IMG[^】]*】', '', x)
    x = re.sub(u'[^\\w\\u4e00-\\u9fff]', '', x)
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    cut, revert, keep = [], [], 0
    for r in c.execute("SELECT b.id,q.stem,q.answer,q.resource_id FROM _ans_nulled_bak b JOIN questions q ON q.id=b.id"):
        s, ans = r['stem'] or '', r['answer'] or ''
        sk, ak = skin(s), skin(ans)
        if not ans.strip():
            continue
        same = ak == sk or (len(sk) >= 8 and (sk in ak or ak in sk)) or (
            len(sk) >= 8 and ak[:12] == sk[:12] and abs(len(ak) - len(sk)) <= 6)
        if not same:
            keep += 1
            continue
        # 尝试裁掉题干
        head = sk[:12]
        rest = ''
        if head and ak.startswith(head) and len(ak) > len(sk) + 4:
            # 在原文里找题干结束位置：按题干后半段定位
            tail_key = sk[-8:]
            pos = ans.find(tail_key)
            if pos > 0:
                rest = ans[pos + len(tail_key):].strip(u' \\t\\n，,。；;：:')
        # 裁切实测产出的多是卷名/标题残片，一律不做，只回退
        revert.append((r['id'], ans))
    print('保留 %d  裁题干后可用 %d  回退为空 %d' % (keep, len(cut), len(revert)))
    for i, o, n in cut[:6]:
        print('  CUT q%d %r -> %r' % (i, o[:60], n[:60]))
    if a.apply:
        c.execute("CREATE TABLE IF NOT EXISTS _ans_nulled_purge_bak(id INTEGER PRIMARY KEY,answer TEXT,act TEXT,at TEXT)")
        c.executemany("INSERT OR REPLACE INTO _ans_nulled_purge_bak VALUES(?,?,?,datetime('now'))",
                      [[i, o, 'cut'] for i, o, n in cut] + [[i, o, 'revert'] for i, o in revert])
        for i, o, n in cut:
            c.execute("UPDATE questions SET answer=? WHERE id=?", (n, i))
        for i, o in revert:
            c.execute("UPDATE questions SET answer='', has_answer=0 WHERE id=?", (i,))
            c.execute("UPDATE quality_flags SET active=1 WHERE flag='answer_nulled' AND qid=?", (i,))
        c.commit()
        print('已写库：裁 %d，回退 %d' % (len(cut), len(revert)))


main()
