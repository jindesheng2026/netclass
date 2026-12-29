# -*- coding: utf-8 -*-
"""登记 D:\资料库\01 教学资源\初中\七年级\数学 下的可解析文件（只登记，不解析）

用法: python tools/_q7_import.py [--run]
跳过: 讲义/教辅整书 子目录、知识点汇总/思维导图/必刷题/五三/教材全解/整书、纯答题卡
输出: data/Q7清单_20261210.csv（parse_batch 用）
"""
import os, sys, re, csv, sqlite3, time
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')
SRC = r'D:\资料库\01 教学资源\初中\七年级\数学'
RUN = '--run' in sys.argv

SKIP_NAME = re.compile(r'知识梳理|知识清单|知识点|思维导图|必刷题|一遍过|五三|教材全解|整书|学案|教案|复习提纲')
SKIP_DIR = re.compile(r'\\(讲义|教辅整书)\\')
ONLY_CARD = re.compile(r'^[\d\s]*答题卡\s*(\(\d*\))?$')


def guess_edition(s):
    for k, v in (('北师大', '北师大版'), ('人教版', '人教版'), ('沪科', '沪科版'), ('苏科', '苏科版'),
                 ('湘教', '湘教版'), ('华师', '华师大版'), ('浙教', '浙教版'), ('青岛', '青岛版'),
                 ('冀教', '冀教版'), ('鲁教', '鲁教版'), ('深圳', '深圳版')):
        if k in s:
            return v
    return ''


def guess_term(s):
    if re.search(r'七上|上册|上学期|第一学期', s):
        return '上'
    if re.search(r'七下|下册|下学期|第二学期', s):
        return '下'
    return ''


def main():
    exist = {r[0] for r in sqlite3.connect(DB).execute('select path from resources')}
    rows, skipped = [], []
    for r, dirs, fs in os.walk(SRC):
        for f in fs:
            if not f.lower().endswith(('.doc', '.docx', '.pdf')):
                continue
            p = os.path.join(r, f)
            rel = os.path.relpath(p, SRC).replace('/', '\\')
            base = os.path.splitext(f)[0]
            if SKIP_DIR.search(p) or SKIP_NAME.search(f) or ONLY_CARD.match(base.strip()):
                skipped.append((p, '讲义/教辅/答题卡')); continue
            if p in exist:
                skipped.append((p, '库里已有')); continue
            st = os.stat(p)
            cat = ('统考真题' if re.search(r'期中|期末|月考|统考|真题|中考', rel) else
                   '模拟卷' if '模拟' in rel else
                   '单元测试' if re.search(r'单元|测试', rel) else
                   '专项训练' if re.search(r'专题|专项|同步练|实验班', rel) else '统考真题')
            parts = rel.split('\\')
            rows.append(dict(path=p, name=f, ext=os.path.splitext(f)[1].lower(), size=st.st_size,
                             mtime=st.st_mtime, stage='初中', grade='七年级', subject='数学',
                             category=cat, edition=guess_edition(rel), book_term=guess_term(rel),
                             unit=(parts[-2] if len(parts) > 1 else base)[:40], year=''))
    print('候选 %d 个，跳过 %d 个' % (len(rows), len(skipped)))
    from collections import Counter
    print('exp:', dict(Counter(x['ext'] for x in rows)))
    print('类目:', dict(Counter(x['category'] for x in rows).most_common()))
    print('跳过原因:', dict(Counter(x[1] for x in skipped)))
    for p, why in skipped[:5]:
        print('   跳过:', why, os.path.basename(p)[:56])
    if not RUN:
        print('（dry，未写库）')
        return

    db = sqlite3.connect(DB)
    db.executemany("""insert into resources
        (path,name,ext,size,mtime,stage,grade,subject,category,edition,book_term,unit,year,
         is_exam,parse_status,question_count,answer_count)
        values (:path,:name,:ext,:size,:mtime,:stage,:grade,:subject,:category,:edition,:book_term,:unit,:year,
                1,'pending',0,0)""", rows)
    db.commit()
    out = os.path.join(ROOT, 'data', 'Q7清单_20261210.csv')
    ids = {r[0]: r[1] for r in db.execute("select id,path from resources where path like ?", (SRC + '%',))}
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh); w.writerow(['id', 'name', 'path', 'ext', 'size'])
        n = 0
        for x in rows:
            if x['path'] in ids:
                w.writerow([ids[x['path']], x['name'], x['path'], x['ext'], x['size']]); n += 1
    print('已登记 %d 卷 -> %s' % (n, out))


if __name__ == '__main__':
    main()
