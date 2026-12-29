# -*- coding: utf-8 -*-
"""D508W 二次清扫：全库定位非护栏题中仍引用已归档广告横幅/二维码的占位(rid+file 双键)，清三字段。
dry-run 默认，--apply 落盘。"""
import os,sys,sqlite3,re,json,datetime,gc,collections,csv
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
CSV=r'E:\jin\netclass\data\export\_d508w_曹老师_md5命中.csv'
pairs=set(); files=set()
with open(CSV,encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        pairs.add((r['rid'],r['file'])); files.add(r['file'])

def strip_imgs(text,drop):
    if not text: return text
    for d in drop: text=re.sub(r'【IMG:'+re.escape(d)+r'】','',text)
    text=re.sub(r'[ \t]*\n[ \t]*','\n',text).strip()
    return text
ADWORD=[r'考四大\s*找帅曹',r'曹老师\s*数学',r'教思考',r'传方法',r'提分快']
def strip_adwords(t):
    if not t: return t
    for p in ADWORD: t=re.sub(p,'',t)
    t=re.sub(r'[ \t]*\n[ \t]*','\n',t); t=re.sub(r'[ \t]{2,}',' ',t).strip()
    return t
def clean_opts(opts,drop):
    if not opts: return opts,[]
    try: arr=json.loads(opts)
    except Exception: return strip_adwords(strip_imgs(opts,drop)),[]
    out=[]; empt=[]
    for i,el in enumerate(arr):
        el=strip_adwords(strip_imgs(el,drop))
        el=re.sub(r'\s+(?<![\d.])1\s+(【IMG:)',r' \1',el)
        el=el.strip()
        body=re.sub(r'【IMG:[^】]+】','',el).strip(); has_img=bool(re.search(r'【IMG:',el))
        if (not body or body=='1' or re.fullmatch(r'[、，,．。°]?',body)) and not has_img:
            empt.append(i); el=''
        out.append(el)
    return json.dumps(out,ensure_ascii=False),empt

con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
rows=con.execute("SELECT * FROM questions").fetchall()
plan=[]; guard=[]
for q in rows:
    rid=str(q['resource_id'])
    blob=' '.join([q['stem'] or '',q['options'] or '',q['analysis'] or '',q['images'] or ''])
    drop=sorted({fn for fn in files if fn in blob and (rid,fn) in pairs})
    if not drop: continue
    g=con.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(q['id'],)).fetchone()[0]
    a=con.execute('SELECT count(*) FROM answers WHERE question_id=?',(q['id'],)).fetchone()[0]
    m=con.execute('SELECT count(*) FROM manual_block WHERE qid=?',(q['id'],)).fetchone()[0]
    if g+a+m>0 or q['id'] in EX:
        guard.append((q['id'],'护栏 G%d/A%d/M%d'%(g,a,m))); continue
    old=re.findall(r'[^\s"\[\],]+\.png',q['images'] or '')
    ni=[x for x in old if x not in drop]
    ns=strip_adwords(strip_imgs(q['stem'],drop))
    no,empt=clean_opts(q['options'],drop)
    na=strip_adwords(strip_imgs(q['analysis'],drop))
    plan.append((q,drop,ni,ns,no,na,empt))
con.close(); gc.collect()
print('二次清扫题',len(plan),'护栏',len(guard))
for qid,why in guard: print('  跳过',qid,why)
for q,drop,ni,ns,no,na,empt in plan:
    print('='*70)
    print(q['id'],'rid',q['resource_id'],'清',len(drop),'留图',len(ni),'空元素',empt)
    print('  STEM:',re.sub(r'\s+',' ',ns)[:90])
    print('  OPTS:',no[:120])
    print('  ANA:',re.sub(r'\s+',' ',na)[:90])
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd508w_resweep_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,drop,ni,ns,no,na,empt in plan:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D508W-RESWEEP',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    sets='stem=?,options=?,analysis=?,images=?'; args=[ns,no,na,json.dumps(ni,ensure_ascii=False)]
    detail='二次清扫残留广告横幅/二维码占位'
    if empt:
        sets+=',opts_bad=1,txt_bad=1,txt_reason=?'; args.append('选项摘广告后存在空/残缺元素(D508W)')
        detail+='; 空元素%s'%empt
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D508W-RESWEEP','FIX',detail,'d508w',ts))
    args.append(qid)
    w.execute(f'UPDATE questions SET {sets} WHERE id=?',args)
    print('已落盘',qid,'清',len(drop),'留',len(ni))
w.commit(); w.close(); print('备份',bk)
