# -*- coding: utf-8 -*-
"""七年级数学重解析结项核对：新旧对照 + 质量体检"""
import sqlite3, os, csv, collections, re
ROOT = r'E:\jin\netclass'
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
PAT = r'D:\资料库\01 教学资源\初中\七年级\数学%'
OLD = dict(卷=2844, 题=60167, 答=39709, parsed=2606, noanswer=236)

print('== 状态分布 ==')
st = {}
for r in c.execute("select parse_status s,count(*) n,sum(question_count) q,sum(answer_count) a from resources where path like ? group by s order by n desc", (PAT,)):
    st[r['s']] = r['n']
    print('  %-9s %5d 卷 %7d 题 %7d 答' % (r['s'], r['n'], r['q'] or 0, r['a'] or 0))
tot_r = sum(st.values())
nq = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.path like ?", (PAT,)).fetchone()[0]
na = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.path like ? and q.has_answer=1", (PAT,)).fetchone()[0]
nopt = c.execute("""select count(*) from questions q join resources r on r.id=q.resource_id
                    where r.path like ? and q.options is not null and q.options not in ('','[]') and q.options<>'null'""", (PAT,)).fetchone()[0]
nopt_bad = c.execute("""select count(*) from questions q join resources r on r.id=q.resource_id
                        where r.path like ? and q.opts_bad=1""", (PAT,)).fetchone()[0]
short = c.execute("""select count(*) from questions q join resources r on r.id=q.resource_id
                     where r.path like ? and length(replace(q.stem, char(10), '')) < 8""", (PAT,)).fetchone()[0]
print('\n== 新旧对照 ==')
print('  卷: %d → %d (%+d)' % (OLD['卷'], tot_r, tot_r - OLD['卷']))
print('  题: %d → %d (%+d)' % (OLD['题'], nq, nq - OLD['题']))
print('  有答案: %d → %d (%+d)' % (OLD['答'], na, na - OLD['答']))
print('  带选项题: %d，坏选项: %d，短题干(<8字): %d (%.2f%%)' % (nopt, nopt_bad, short, short * 100.0 / max(nq, 1)))
print('  noanswer 卷: %d → %d' % (OLD['noanswer'], st.get('noanswer', 0)))
print('  挂起待确认(review): %d' % st.get('review', 0))

print('\n== 题量前 10 卷 ==')
for r in c.execute("select name,question_count,answer_count,quality from resources where path like ? order by question_count desc limit 10", (PAT,)):
    print('  %4d题 %4d答 q%-3s %s' % (r['question_count'], r['answer_count'], r['quality'], r['name'][:52]))

print('\n== 0 题卷的原因分布 ==')
for r in c.execute("""select parse_status s, substr(coalesce(parse_msg,'(空)'),1,20) m, count(*) n
                      from resources where path like ? and question_count=0 group by s,m order by n desc limit 8""", (PAT,)):
    print('  %-9s %4d  %s' % (r['s'], r['n'], r['m']))

print('\n== 抽样 6 题 ==')
for r in c.execute("""select q.seq,q.qtype,q.stem,q.answer,length(q.options) lo from questions q join resources r on r.id=q.resource_id
                      where r.path like ? and r.question_count between 20 and 40 order by random() limit 6""", (PAT,)):
    print('  #%s %s opt=%s\n    %s\n    A=%r' % (r['seq'], r['qtype'], r['lo'], (r['stem'] or '')[:60].replace('\n', ' '), (r['answer'] or '')[:40]))
c.close()
