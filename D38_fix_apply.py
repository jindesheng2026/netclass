# -*- coding: utf-8 -*-
"""D38 可修剥离: 2140742 选项尾解析图; 1873639 页眉碎片+解析尾下题横幅。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, re, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
IMG=re.compile(r'【IMG:([^】]+)】')
# 解析尾: 下一题题型横幅 + 下题方程组残片(花括号字符 ìíïî)
re_tail=re.compile(r'\s*题型[一二三四五六七八九十]+[^\n]*\n(?:ì|í|ï|î)[^\n]*(?:\n[^\n]*)?\s*$')
re_page=re.compile(r'[ \t]*页(?=\s*【IMG:)')

con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
plans=[]

# 2140742: 选项尾解析截图剥离
d=con.execute('select * from questions where id=2140742').fetchone()
opts=json.loads(d['options']); imgs=json.loads(d['images'])
o3=opts[3]; o3_new=IMG.sub('',o3).strip()
assert o3_new=='1 个', o3_new
fn=IMG.findall(o3)[0]
opts[3]=o3_new; imgs=[x for x in imgs if x!=fn]
plans.append((d,'options',json.dumps(opts,ensure_ascii=False),'images',json.dumps(imgs,ensure_ascii=False),
              '选项D尾混入答案+详解解析截图,剥离(解析文本层已完整);移除误挂图',fn))

# 1873639: 题干页眉"页" + 解析尾下题横幅
d=con.execute('select * from questions where id=1873639').fetchone()
stem=d['stem']; ana=d['analysis']; imgs2=json.loads(d['images'])
stem_new=re_page.sub('',stem).rstrip()
ana_new=re_tail.sub('',ana).rstrip()
assert '题型十八' not in ana_new
plans.append((d,'stem',stem_new,'analysis',ana_new,'题干页眉"页"碎片剥离;解析尾下题"题型十八 三元一次方程组"横幅及方程组残片剥离',None))

con.close()
for d,k1,v1,k2,v2,note,fn in plans:
    print('#%d rid%s'%(d['id'],d['resource_id']))
    print('  %s OLD:'%k1,repr(d[k1]))
    print('  %s NEW:'%k1,repr(v1))
    print('  %s OLD:'%k2,repr(d[k2]))
    print('  %s NEW:'%k2,repr(v2))
    print('  说明:',note)

if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd38_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for d,k1,v1,k2,v2,note,fn in plans:
    qid=d['id']; old=dict(d)
    json.dump(old,open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute('UPDATE questions SET %s=?,%s=? WHERE id=?'%(k1,k2),(v1,v2,qid))
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (qid,d['resource_id'],'D38',d['qtype'],d['has_answer'],old['stem'],old['options'],old['answer'],old['analysis'],old['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,d['resource_id'],'D38-FIX','FIX',note,'d38',ts))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",
        (d['resource_id'],d['resource_id'],d['resource_id']))
w.commit()
after={'total':w.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
       'pool':w.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('已落盘 备份',bk,'基线',after)
w.close()
