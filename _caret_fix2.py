# -*- coding: utf-8 -*-
u"""^ 表示法第二轮：数字^数字、多字符数字幂逐位转上标；水印里的 ^ 删掉。

第一轮（_caret_fix.py）只处理「字母/右括号/汉字 + ^ + 单个数字」，漏了
「数字 + ^ + 数字」（2^2、3^2）和「)^2013」这类多位指数。这里补上，
仍然只做 Unicode 上标（render_q 不认 ^{}）。

用法：
  python _caret_fix2.py            dry run，只统计 + 写台账
  python _caret_fix2.py --apply    写库（备份 _caret2_bak）
"""
import argparse
import csv
import os
import re
import sqlite3
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')

DB = r"E:\jin\netclass\data\app.db"
LEDGER = r"E:\jin\netclass\data\export\_caret2_台账.csv"

SUP = str.maketrans(u'0123456789', u'⁰¹²³⁴⁵⁶⁷⁸⁹')
BASE_OK = set(u'0123456789'
              u'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
              u'𝑥𝑦𝑧𝑎𝑏𝑐𝑑𝑒𝑓𝑔ℎ𝑖𝑗𝑘𝑙𝑚𝑛𝑜𝑝𝑞𝑟𝑠𝑡𝑢𝑣𝑤'
              u'）)]}])')

# ^ 后 1~4 位数字，且数字段后面不再接数字（排除 2.35^2x 之外的歧义）
RE_POW = re.compile(u'\\^(\\d{1,4})(?![0-9])')
# 水印噪声：汉字/符号 + ^ + 符号或汉字
RE_NOISE = re.compile(u'([\u4e00-\u9fff%&#~@*\\[\\]{}<>|])\\^([^0-9a-zA-Z{])')
RE_NOISE2 = re.compile(u'([^0-9a-zA-Z])\\^([\u4e00-\u9fff%&#~@*])')


def fix_one(s):
    """返回 (新串, 幂次数, 噪声数)。"""
    n_pow = [0]
    n_noise = [0]

    def _pow(m):
        st = m.start()
        prev = s[st - 1] if st > 0 else ''
        if prev not in BASE_OK:
            return m.group(0)
        n_pow[0] += 1
        return m.group(1).translate(SUP)

    out = RE_POW.sub(_pow, s)
    out2 = RE_NOISE.sub(lambda m: m.group(1) + m.group(2), out)
    n_noise[0] += len(RE_NOISE.findall(out))
    out3 = RE_NOISE2.sub(lambda m: m.group(1) + m.group(2), out2)
    n_noise[0] += len(RE_NOISE2.findall(out2))
    return out3, n_pow[0], n_noise[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT id, resource_id, stem FROM questions "
                        "WHERE pickable=1 AND instr(stem,'^')>0 ORDER BY id").fetchall()
    if a.limit:
        rows = rows[:a.limit]
    print(u"候选 %d 题" % len(rows))

    nq = n_pow = n_noise = 0
    ledger = []
    bak = []
    for r in rows:
        old = r['stem'] or ''
        new, np_, nn_ = fix_one(old)
        if new == old:
            continue
        nq += 1
        n_pow += np_
        n_noise += nn_
        ledger.append([r['id'], r['resource_id'], old[:120].replace('\n', ' '),
                       new[:120].replace('\n', ' '), np_, nn_])
        bak.append((r['id'], r['resource_id'], old, new))

    print(u"命中 %d 题：幂 %d 处、噪声 %d 处" % (nq, n_pow, n_noise))

    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    with open(LEDGER, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow([u'题ID', u'卷ID', u'旧题干', u'新题干', u'幂处', u'噪声处'])
        w.writerows(ledger)
    print(u"台账 -> %s" % LEDGER)

    for row in ledger[:6]:
        print(u"  %s %s => %s" % (row[0], row[2], row[3]))

    if not a.apply:
        print(u"（dry run，未写库）")
        return
    conn.execute("""CREATE TABLE IF NOT EXISTS _caret2_bak(
                      qid INTEGER, rid INTEGER, old_stem TEXT, new_stem TEXT, at TEXT)""")
    at = time.strftime('%Y-%m-%d %H:%M:%S')
    conn.executemany("INSERT INTO _caret2_bak VALUES (?,?,?,?,?)",
                     [(q, rid, o, n, at) for q, rid, o, n in bak])
    conn.executemany("UPDATE questions SET stem=? WHERE id=?", [(n, q) for q, _, _, n in bak])
    conn.commit()
    print(u"已写库 %d 题，备份 _caret2_bak" % len(bak))


if __name__ == '__main__':
    main()
