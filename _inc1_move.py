# -*- coding: utf-8 -*-
"""族A 批量搬移 dry：analysis 里的题干后半段搬回 stem"""
import sys, re, csv, json
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_qincA_bak'

KEY = re.compile(u'(请你解下列问题|请解决下列问题|解决下列问题|解答下列问题)')
SUB = re.compile(u'^\\s*[（(]\\s*[0-9一二三四五]\\s*[）)]')
NONE_TAIL = re.compile(u'(17\\.|分层练习|学生版|解析版|能力提升练|知识点\\s*0[0-9]|题型[一二三四五六七八九十]|【即学即练】)')

def split_anl(an):
    """analysis 前半是材料题的示范解答、后半是题干小问，整段都属题干；只有页脚/板块标题是噪声"""
    if not KEY.search(an or ''):
        return None
    m2 = NONE_TAIL.search(an or '')
    head = ((an[:m2.start()] if m2 else an) or '').strip()
    tail = ((an[m2.start():] if m2 else '') or '').strip()
    return head, tail

def main():
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        rows = c.execute("""select id,resource_id,seq,stem,analysis,answer from questions
                            where pickable=1 and length(stem)<=120
                              and (stem like '%材料%' or stem like '%阅读下列%' or stem like '%再解答%')
                              and stem not like '%(1)%' and stem not like '%（1）%' and stem not like '%①%'
                              and (analysis like '%请你解下列问题%' or analysis like '%解决下列问题%'
                                   or analysis like '%解答下列问题%')
                         """).fetchall()
        print('候选', len(rows))
        out = []
        for qid, rid, seq, st, an, ans in rows:
            sp = split_anl(an or '')
            if not sp:
                print('  跳过 #%s 无关键句' % qid)
                continue
            head, tail = sp
            new_stem = (st or '').rstrip() + '\n' + head
            new_anl = '' if NONE_TAIL.search(tail or '') else tail
            out.append((qid, rid, seq, st, new_stem, an, new_anl, ans))
        print('可搬 %d / %d' % (len(out), len(rows)))
        for o in out[:5]:
            print('\n#%s seq%s' % (o[0], o[2]))
            print('  旧stem:', (o[3] or '').replace('\n', ' ⏎ ')[:90])
            print('  新stem:', (o[4] or '').replace('\n', ' ⏎ ')[-140:])
            print('  新anl :', (o[6] or '').replace('\n', ' ⏎ ')[:70] or '(空)')

        with open(r'E:\jin\netclass\data\export\题干缺小问_搬移_20261214.csv', 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['题号', '卷ID', '题序', '旧stem', '新stem', '旧analysis', '新analysis'])
            for o in out:
                w.writerow([o[0], o[1], o[2], (o[3] or '').replace('\n', ' '), o[4].replace('\n', ' '),
                            (o[5] or '').replace('\n', ' '), (o[6] or '').replace('\n', ' ')])

        if not APPLY:
            print('\n[dry] 未写库')
            return
        c.execute('create table if not exists %s as select * from questions where 0' % BAK)
        for o in out:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (o[0],))
        for o in out:
            c.execute('update questions set stem=?, analysis=? where id=?', (o[4], o[6], o[0]))
        c.commit()
        print('[apply] 搬 %d 题，备份 %s' % (len(out), BAK))

if __name__ == '__main__':
    main()
