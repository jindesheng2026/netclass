import sys, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows=list(csv.DictReader(open('data/待解析_语文英语_文档批.csv',encoding='utf-8-sig')))
ids=[int(r['id']) for r in rows]
data=db.qall('select id,name,subject,question_count qn,answer_count an,parse_status from resources where id in (%s)'%','.join('?'*len(ids)),ids)
sk=fa=low=0
for r in data:
    if r['parse_status']=='scanned':
        db.execute("update resources set parse_status='skipped', parse_msg='扫描版PDF，按严格口径不入库', internal_only=1 where id=?",(r['id'],)); sk+=1
    elif r['parse_status']=='failed':
        db.execute("update resources set parse_status='skipped', parse_msg='版式异常仅0题，放弃', internal_only=1 where id=?",(r['id'],)); fa+=1
    elif (r['an'] or 0) < 3:
        db.execute("update resources set internal_only=1 where id=?",(r['id'],))
        db.execute("update questions set pickable=0 where resource_id=?",(r['id'],)); low+=1
print('标 skipped：扫描PDF %d、版式异常 %d；答案不足转内部 %d' % (sk,fa,low))
tot=db.q1("select count(*) n from questions where resource_id in (%s)"%','.join('?'*len(ids)))
ans=db.q1("select count(*) n from questions where resource_id in (%s) and has_answer=1"%','.join('?'*len(ids)))
print('本批入库题 %d，有答案 %d（%.1f%%）' % (tot['n'], ans['n'], ans['n']/tot['n']*100))
ok=db.q1("select count(*) n from resources where id in (%s) and parse_status='parsed' and answer_count>=3"%','.join('?'*len(ids)))
print('合格卷（parsed 且答案≥3）:', ok['n'])
# 全库语文/英语现状
for sj in ('语文','英语'):
    r=db.q1("""select count(*)卷, sum(question_count)题, sum(answer_count)答,
      sum(case when parse_status='parsed' then 1 else 0 end)已解析 from resources where subject=? and parse_status not in ('skipped')""",(sj,))
    print('%s 全库：%d 卷 / %d 题 / %d 答（%.1f%%），parsed %d 卷' % (sj, r['卷'], r['题'] or 0, r['答'] or 0, (r['答'] or 0)/(r['题'] or 1)*100, r['已解析']))
