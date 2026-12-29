# -*- coding: utf-8 -*-
"""answer_nulled 恢复：这些题的答案在 D66（2026-12-09）被清空，原因多为「括号不闭合/以题号开头/小问空壳」
等格式问题，答案本身未必错。从 12-06 备份库读回原答案，清洗后回填。
用法: python _ans_nulled_restore.py [--apply] [--preview N]
"""
import argparse, csv, re, sqlite3, sys

DB = r'E:\jin\netclass\data\app.db'
OLD = r'E:\jin\netclass\data\backup\_app_before_pickfix_20261206_200035.db'
OUT = r'E:\jin\netclass\data\export\answer_nulled恢复台账_20261212.csv'

PREFIX = re.compile(u'^[（(【\\[]?\\s*(?:解答|解析|解|答|分析|答案|答案与解析|答案及解析)\\s*[）)】\\]]?\\s*[：:]?\\s*')
STUB = re.compile(u'[（(][^）)\\n]{1,2}(?=\\s|，|,|。|；|;|\\n|$)')
BADONLY = re.compile(u'^[\\s．。，、；：\\-—－()（）【】]*$')
NOISE = re.compile(u'【IMG[^】]*】|【FIG[^】]*】')


def clean(a):
    s = (a or '').strip()
    if not s:
        return ''
    for _ in range(2):
        s = PREFIX.sub('', s).strip()
    s = STUB.sub('', s).strip()
    s = re.sub(u'\\s{2,}', ' ', s).strip()
    m = re.match(u'^(\\d{1,4})[．.。]\\s*$', s)
    if m:
        return m.group(1)
    if BADONLY.match(s):
        return ''
    if len(NOISE.sub('', s)) < 2:
        return ''
    if re.match(u'^(?:如图|如右图|如左图|略|见图|画图|作图)\\s*[：:]?\\s*(?:\\d{1,4})?\\s*$', s):
        return ''
    if ('答：' not in s) and ('故答案为' not in s) and not re.search(u'\\d', s):
        return ''
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--preview', type=int, default=0)
    a = ap.parse_args()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("ATTACH DATABASE ? AS old", (OLD,))
    rows = list(c.execute(
        "SELECT f.qid, q.stem, q.answer, q.qtype FROM quality_flags f JOIN questions q ON q.id=f.qid "
        "WHERE f.flag='answer_nulled' AND f.active=1 AND q.pickable=1"))
    todo, skip_empty, missing, dirty = [], 0, 0, 0
    for r in rows:
        old = c.execute("SELECT answer FROM old.questions WHERE id=?", (r['qid'],)).fetchone()
        if not old or not (old[0] or '').strip():
            missing += 1
            continue
        na = clean(old[0])
        if not na:
            skip_empty += 1
            continue
        if r['answer'] and r['answer'].strip():
            continue  # 已有答案，不动
        todo.append((r['qid'], r['stem'] or '', old[0], na))
        if a.preview and len(todo) <= a.preview:
            print('=' * 74)
            print('q%s 原答案=%r' % (r['qid'], (old[0] or '')[:100]))
            print('   清洗后=%r' % na[:100])
            print('   题干=%r' % (r['stem'] or '')[:70])
    print('在池 flag %d  旧库缺 %d  清洗后为空 %d  可恢复 %d' % (len(rows), missing, skip_empty, len(todo)))
    if a.apply and todo:
        c.execute("CREATE TABLE IF NOT EXISTS _ans_nulled_bak(id INTEGER PRIMARY KEY,answer TEXT,at TEXT)")
        c.executemany("INSERT OR REPLACE INTO _ans_nulled_bak VALUES(?,?,datetime('now'))", [[t[0], t[3]] for t in todo])
        for qid, stem, olda, na in todo:
            c.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?", (na, qid))
        c.execute("UPDATE quality_flags SET active=0 WHERE flag='answer_nulled' AND qid IN (SELECT id FROM questions WHERE answer IS NOT NULL AND answer<>'')")
        rids = set(t[0] for t in c.execute("SELECT resource_id FROM questions WHERE id IN (SELECT id FROM _ans_nulled_bak)"))
        for rid in rids:
            h = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND answer<>''", (rid,)).fetchone()[0]
            c.execute("UPDATE resources SET answer_count=? WHERE id=?", (h, rid))
        c.commit()
        with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['题ID', '题干', '原答案(清空前)', '清洗后答案', '结论'])
            for qid, stem, olda, na in todo:
                w.writerow([qid, stem[:80], olda[:120], na[:120], '已恢复'])
        print('已回填 %d 条，卷级 answer_count 重算 %d 卷，台账 -> %s' % (len(todo), len(rids), OUT))


main()
