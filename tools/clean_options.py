"""选择题选项污染清洗：截掉选项尾部混入的讲义结构 / 页眉页脚 / 水印。

起因：卷 737820 的选项被抽成 ["a2","a2 +1","2 a 题型三、同类二次根式"]，
讲义结构文本进了选项；生物卷则把「第 1 页 共 8 页」「学科网」重复水印粘在末项。

只截尾部、不改前段；截断后为空或出现重复项则该题出池（opts_bad=1）。
用法：python tools/clean_options.py [--run]，默认干跑。
明细：data/export/选项污染清洗_明细_20261205.csv
"""
import os
import re
import sys
import csv
import json
import sqlite3

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa

DB = config.DB_PATH
OUT = os.path.join(config.DATA_DIR, 'export', '选项污染清洗_明细_20261205.csv')

MARK = re.compile(
    r'\s*(?:题型[一二三四五六七八九十\d]|考点[一二三四五六七八九十\d]|考向[一二三四五六七八九十\d]?'
    r'|分层练习|过关练|提升练|拓展练|课时[一二三四五六七八九十\d]|知识梳理|易错点|重难点'
    r'|解题技巧|方法点拨|考点归纳|例题精讲|变式[一二三四五六七八九十\d]'
    r'|第\s*\d+\s*页|共\s*\d+\s*页|20\d\d\s*[-—]\s*20?\d{2}\s*学年度|学年度'
    r'|微信公众号|学科网|菁优网)')
DUP = re.compile(r'(.)\1{3,}')
TAILJUNK = re.compile(r'[，,、\s]+$')


def clean_one(x):
    y = MARK.split(x)[0]
    m = DUP.search(y)
    if m:
        y = y[:m.start()]
    y = TAILJUNK.sub('', y).strip()
    y = re.sub(r'\s*(初二|初一|初三|高一|高二|高三)?(生物|数学|物理|化学|语文|英语|历史|地理|政治|道法)$', '', y).strip()
    return y


def main():
    run = '--run' in sys.argv
    conn = sqlite3.connect(DB, timeout=180)
    conn.text_factory = str
    cur = conn.cursor()
    rows = cur.execute("""SELECT q.id,q.resource_id,r.name,q.options FROM questions q
                          JOIN resources r ON r.id=q.resource_id
                          WHERE q.qtype='choice' AND q.pickable=1
                            AND (q.options LIKE '%题型%' OR q.options LIKE '%考点%' OR q.options LIKE '%页%'
                                 OR q.options LIKE '%学年度%' OR q.options LIKE '%学科网%'
                                 OR q.options LIKE '%菁优网%' OR q.options LIKE '%课时%')""").fetchall()
    fix, drop, changes = 0, 0, []
    for qid, rid, name, opt in rows:
        try:
            o = json.loads(opt or '[]')
        except Exception:
            continue
        new = [clean_one(x or '') for x in o]
        if new == o:
            continue
        bad = any(len(y) == 0 for y in new) or len(set(new)) < len(new)
        changes.append((qid, rid, name, json.dumps(o, ensure_ascii=False), json.dumps(new, ensure_ascii=False), 'DROP' if bad else 'FIX'))
        if bad:
            drop += 1
        else:
            fix += 1
    print('待处理 %d 题：可截断 %d，截断后失效 %d' % (len(changes), fix, drop))
    for c in changes[:6]:
        print(' ', c[5], c[0], c[3][:70], '->', c[4][:70])
    if not run:
        print('干跑结束，加 --run 写库')
        return
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['题id', '卷id', '卷名', '原选项', '新选项', '动作'])
        w.writerows(changes)
    for qid, rid, name, old, new, act in changes:
        if act == 'FIX':
            cur.execute('UPDATE questions SET options=? WHERE id=?', (new, qid))
        else:
            cur.execute("UPDATE questions SET opts_bad=1, pickable=0 WHERE id=?", (qid,))
    conn.commit()
    print('已写库 -> %s' % OUT)


if __name__ == '__main__':
    main()
