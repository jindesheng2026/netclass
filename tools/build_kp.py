# -*- coding: utf-8 -*-
"""知识点标签试点：勾股定理跨版本。

1) 补版本：resources.edition 为空/未标注，且路径里唯一出现一个版本词的，按路径回填。
2) 建知识点：questions 增加 kp 列；池内题干含「勾股」的题打 kp='勾股定理'。
3) 建对照表 kp_dict：知识点 ↔ 版本 ↔ 册次 ↔ 章号。章号取语料路径里的实际证据
   （第N章 / 专题N.x），票数 <2 标「证据单薄待核」，不凭记忆写教材目录。

用法：python tools/build_kp.py [--run]
"""
import sqlite3, re, sys, collections, csv

DB = r'E:\jin\netclass\data\app.db'
KP = '勾股定理'
KW = '%勾股%'

EDITIONS = [
    ('北师大', '北师大版'), ('人教', '人教版'), ('华师', '华师大版'), ('苏科', '苏科版'),
    ('湘教', '湘教版'), ('冀教', '冀教版'), ('浙教', '浙教版'), ('沪科', '沪科版'),
    ('青岛', '青岛版'), ('北京版', '北京版'), ('沪教', '沪教版（五四制）'), ('鲁教', '鲁教版（五四制）'),
    ('沪粤', '沪粤版'), ('教科', '教科版'),
]
PAT_CH = re.compile(r'第\s*([0-9]{1,2})\s*章')
PAT_SP = re.compile(r'专题\s*([0-9]{1,2})\.[0-9]')
VOLS = ('七上', '七下', '八上', '八下', '九上', '九下')
VOLNAME = {'七上': '七年级上册', '七下': '七年级下册', '八上': '八年级上册',
           '八下': '八年级下册', '九上': '九年级上册', '九下': '九年级下册'}


def eds_in(text):
    out = []
    for k, v in EDITIONS:
        if k in (text or '') and v not in out:
            out.append(v)
    return out


def vol_in(text):
    for v in VOLS:
        if v in (text or ''):
            return v
    return ''


def main():
    run = '--run' in sys.argv
    c = sqlite3.connect(DB, timeout=60)
    c.text_factory = str
    cur = c.cursor()
    cols = [r[1] for r in cur.execute("pragma table_info(questions)")]
    has_kp = 'kp' in cols
    print('questions.kp 列', '已存在' if has_kp else '不存在')

    # 1) 版本回填
    rows = cur.execute("""select id, path, name, coalesce(edition,'') from resources
        where coalesce(edition,'')='' or edition='未标注版本'""").fetchall()
    fill = []
    for rid, path, name, ed in rows:
        e = eds_in((path or '') + ' ' + (name or ''))
        if len(e) == 1:
            fill.append((e[0], rid))
    print('版本可从路径唯一判定 %d 卷（原空/未标注 %d 卷）' % (len(fill), len(rows)))
    if run and fill:
        cur.executemany("update resources set edition=? where id=?", fill)
        c.commit()

    # 2) 知识点列与标签
    if run and not has_kp:
        cur.execute("alter table questions add column kp TEXT")
        c.commit()
        print('已加 kp 列')
    if run:
        cur.execute("create index if not exists idx_q_kp on questions(kp)")
        cur.execute("update questions set kp=NULL where kp=?", (KP,))
        cur.execute("""update questions set kp=? where pickable=1 and stem like ?
            and resource_id in (select id from resources where subject='数学')""", (KP, KW))
        ntag = cur.rowcount
        c.commit()
        print('打标 kp=%s 共 %d 题' % (KP, ntag))
    else:
        ntag = cur.execute("select count(*) from questions where pickable=1 and stem like ?",
                           (KW,)).fetchone()[0]
        print('【dry-run】可打标 %d 题' % ntag)

    # 3) 对照表（章号按语料证据）
    ev = collections.defaultdict(lambda: {'pair': collections.Counter(), 'n': 0})
    for rid, path, name, ed in cur.execute("""select distinct r.id, r.path, r.name, coalesce(r.edition,'')
        from questions q join resources r on r.id=q.resource_id
        where q.stem like ? and coalesce(r.edition,'')<>''""", (KW,)):
        t = (path or '') + ' ' + (name or '')
        d = ev[ed]
        d['n'] += 1
        m = PAT_CH.search(t) or PAT_SP.search(t)
        if not m:
            continue
        kind = 'ch' if PAT_CH.search(t) else 'sp'
        d['pair'][(vol_in(t), m.group(1), kind)] += 1

    print('\n%-14s %5s %-6s %-8s %s' % ('版本', '卷数', '册次', '章号', '证据/备注'))
    out_rows = []
    for ed, d in sorted(ev.items(), key=lambda x: -x[1]['n']):
        if not d['pair']:
            print('%-14s %5d %-6s %-8s %s' % (ed, d['n'], '-', '-', '无章号证据'))
            out_rows.append([KP, '数学', ed, '', '', KP, d['n'], '无章号证据，待核'])
            continue
        (vol, ch, kind), votes = d['pair'].most_common(1)[0]
        note = '%d票%s' % (votes, '章' if kind == 'ch' else '专题')
        if votes < 2:
            note += '，证据单薄待核'
        if not vol:
            note += '，册次缺失'
        print('%-14s %5d %-6s %-8s %s' % (ed, d['n'], vol or '-', ch, note))
        out_rows.append([KP, '数学', ed, VOLNAME.get(vol, ''), ch, KP, d['n'], note])
    out_rows.sort(key=lambda r: -r[6])

    csvp = r'E:\jin\netclass\data\export\知识点_勾股定理_版本对照_20261205.csv'
    with open(csvp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['知识点', '学科', '版本', '册次', '章号', '章节名', '相关卷数', '备注'])
        w.writerows(out_rows)
    print('对照表 ->', csvp)

    if run:
        cur.execute("""create table if not exists kp_dict(
            kp text, subject text, edition text, term text, chapter text, chapter_title text,
            vols int, note text, primary key(kp, edition))""")
        cur.executemany("""insert or replace into kp_dict
            (kp,subject,edition,term,chapter,chapter_title,vols,note) values(?,?,?,?,?,?,?,?)""", out_rows)
        c.commit()
        print('kp_dict 写入 %d 行' % len(out_rows))

    # 4) 检索验证
    print('\n-- 检索验证：kp=勾股定理 按版本分组（池内）')
    cond = "q.kp=?" if (run or has_kp) else "q.stem like ?"
    arg = KP if (run or has_kp) else KW
    tot = 0
    for r in cur.execute("""select coalesce(nullif(r.edition,''),'<未标版本>') ed, count(*) n,
        count(distinct r.id) vols, sum(case when q.has_answer=1 then 1 else 0 end) ans
        from questions q join resources r on r.id=q.resource_id
        where """ + cond + """ and q.pickable=1 group by 1 order by 2 desc""", (arg,)):
        tot += r[1]
        print('   %-16s %5d 题  %3d 卷  有答案 %d' % (r[0], r[1], r[2], r[3]))
    print('   合计 %d 题' % tot)
    c.close()


if __name__ == '__main__':
    main()
