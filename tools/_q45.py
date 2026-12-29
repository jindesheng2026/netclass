import sqlite3, re, collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select id, name, path, coalesce(grade,''), coalesce(category,'') from resources
 where coalesce(trim(subject),'')='' and parse_status='parsed'""").fetchall()
print('卷数', len(rows))
SUBJ=['数学','物理','化学','生物','语文','英语','道德与法治','道法','政治','历史','地理','科学','信息技术','音乐','美术','体育']
cnt=collections.Counter(); hit_name=collections.Counter(); hit_path=collections.Counter()
for rid,name,path,grade,cat in rows:
    n=name or ''; p=path or ''
    hn=[s for s in SUBJ if s in n]
    hp=[s for s in SUBJ if s in p]
    if len(hn)==1: hit_name[hn[0]]+=1
    elif len(hn)>1: cnt['name多命中']+=1
    if len(hp)==1: hit_path[hp[0]]+=1
    elif len(hp)>1: cnt['path多命中']+=1
    if not hn and not hp: cnt['都没命中']+=1
print('卷名唯一命中', hit_name.most_common())
print('路径唯一命中', hit_path.most_common())
print('异常', cnt.most_common())
print('-- 20 个样例')
for r in rows[:20]: print('  ', r[0], '|', r[1][:40], '|', r[2][-60:], '|', r[3], r[4])
