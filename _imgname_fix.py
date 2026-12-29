# -*- coding: utf-8 -*-
"""IMG 文件名上标化修复：p{rid}_x²_{..}.png / x³_ → x2_ / x3_
用法：python _imgname_fix.py [--apply]
"""
import os, re, sys, sqlite3, time

DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
FIX = re.compile(u'(p\\d+_x)[²³](_)')
IMGREF = re.compile(u'p\\d+_x[²³]_[\\d_]+(?:\\.png|\\.jpg)')


def conv(s):
    def _rep(m):
        return m.group(1) + (u'2' if u'²' in m.group(0) else u'3') + m.group(2)
    return FIX.sub(_rep, s or u'')


def main():
    apply = '--apply' in sys.argv
    conn = sqlite3.connect(DB)
    conn.execute('PRAGMA busy_timeout=300000')
    cond = ("instr(stem,'_x²_')>0 or instr(stem,'_x³_')>0 "
            "or instr(options,'_x²_')>0 or instr(options,'_x³_')>0 "
            "or instr(answer,'_x²_')>0 or instr(answer,'_x³_')>0 "
            "or instr(analysis,'_x²_')>0 or instr(analysis,'_x³_')>0")
    rows = conn.execute("select id,resource_id,stem,options,answer,analysis from questions where " + cond).fetchall()
    vols = set(r[1] for r in rows)
    occ = sum(len(FIX.findall(r[i] or u'')) for r in rows for i in (2, 3, 4, 5))
    print('涉题 %d / 涉卷 %d / 引用处 %d' % (len(rows), len(vols), occ))
    bad = 0
    checked = 0
    for r in rows:
        for f in IMGREF.findall(r[2] or u''):
            checked += 1
            good = f.replace(u'²', u'2').replace(u'³', u'3')
            if not os.path.exists(os.path.join(MEDIA, str(r[1]), good)):
                bad += 1
                if bad <= 5:
                    print('   修复后仍无文件：卷%s %s' % (r[1], good))
    print('引用 %d 处，修复后磁盘缺文件 %d 处' % (checked, bad))
    if not apply:
        print('dry 完成，未写库')
        return
    t0 = time.time()
    conn.execute("create table if not exists _imgname_sup_bak(qid integer primary key, rid integer,"
                 " stem_old text, options_old text, answer_old text, analysis_old text, tag text)")
    for r in rows:
        conn.execute("insert or replace into _imgname_sup_bak(qid,rid,stem_old,options_old,answer_old,analysis_old,tag)"
                     " values(?,?,?,?,?,?,?)", (r[0], r[1], r[2], r[3], r[4], r[5], 'x23_sup'))
        conn.execute("update questions set stem=?,options=?,answer=?,analysis=? where id=?",
                     (conv(r[2]), conv(r[3]), conv(r[4]), conv(r[5]), r[0]))
    conn.commit()
    print('已修 %d 题 / %d 卷，%.1fs，备份 _imgname_sup_bak' % (len(rows), len(vols), time.time() - t0))


if __name__ == '__main__':
    main()
