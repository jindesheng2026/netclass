# -*- coding: utf-8 -*-
"""只摘「严格档」的跨页/废图引用（dry 默认；--apply 写库）"""
import os, re, sys, csv, sqlite3

DB = r"E:\jin\netclass\data\app.db"
SRC = r"E:\jin\netclass\data\export\跨页串图_严格_20261212.csv"
IMGNAME = re.compile(u'p\\d+_x\\d_[\\d_]+\\.(?:png|jpg)')


def main():
    apply = '--apply' in sys.argv
    rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))
    conn = sqlite3.connect(DB)
    conn.execute('PRAGMA busy_timeout=300000')
    for r in rows:
        qid, rid, f = int(r['qid']), int(r['rid']), r['串进来的图']
        stem, imgs = r['题干'], r['images']
        print(qid, rid, f, '| 摘前 stem 引用数', (stem or u'').count(u'【IMG:%s】' % f))
        if not apply:
            continue
        ns = (stem or u'').replace(u'【IMG:%s】' % f, u'')
        ns = re.sub(u'[ ]{2,}', u' ', ns).strip()
        lst = [x for x in IMGNAME.findall(imgs or u'') if x != f]
        ni = u'[' + u', '.join('"%s"' % x for x in lst) + u']'
        conn.execute("create table if not exists _img_cross_bak(qid integer primary key, rid integer,"
                     " img text, stem_old text, images_old text, tag text)")
        conn.execute("insert or replace into _img_cross_bak(qid,rid,img,stem_old,images_old,tag)"
                     " values(?,?,?,?,?,?)", (qid, rid, f, stem, imgs, 'cross_strict'))
        conn.execute("update questions set stem=?, images=? where id=?", (ns, ni, qid))
    if apply:
        conn.commit()
        print('已摘 %d 条，备份 _img_cross_bak' % len(rows))
    else:
        print('dry：%d 条待摘' % len(rows))


if __name__ == '__main__':
    main()
