# -*- coding: utf-8 -*-
"""D508W 曹老师数学广告族批量摘除：md5 精确命中横幅/人像二维码，从 images/stem/options/analysis 移除。
护栏(GT/answers/manual_block/EX)跳过；dry-run 默认，--apply 落盘。"""
import os,sys,sqlite3,re,json,datetime,gc,collections,csv
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
CSV=r'E:\jin\netclass\data\export\_d508w_曹老师_md5命中.csv'

# 广告文件 -> qids
ad_files=set(); ref=collections.defaultdict(list)
with open(CSV,encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        ad_files.add(r['file'])
        if r['qids']:
            for q in r['qids'].split(';'): ref[int(q)].append(r['file'])
print('md5命中广告文件',len(ad_files),'被引用题',len(ref))

def strip_imgs(text,drop):
    if not text: return text
    for d in drop:
        text=re.sub(r'【IMG:'+re.escape(d)+r'】','',text)
    text=re.sub(r'[ \t]*\n[ \t]*','\n',text).strip()
    return text

# 页眉横幅文字乱序残文（曹老师数学/教思考/传方法/提分快 切块后乱序）
ADWORD_PATS=[r'考四大\s*找帅曹', r'曹老师\s*数学', r'教思考', r'传方法', r'提分快']
def strip_adwords(text):
    if not text: return text
    for p in ADWORD_PATS:
        text=re.sub(p,'',text)
    text=re.sub(r'[ \t]*\n[ \t]*','\n',text)
    text=re.sub(r'[ \t]{2,}',' ',text).strip()
    return text

def clean_opts(opts_json,drop):
    if not opts_json: return opts_json,[]
    try: arr=json.loads(opts_json)
    except Exception:
        t=strip_imgs(opts_json,drop); t=strip_adwords(t); return t,[]
    out=[]; empt=[]
    for idx,el in enumerate(arr):
        el=strip_imgs(el,drop); el=strip_adwords(el)
        # 孤立页眉序号 1：IMG 前 / IMG 后行尾 / 文本尾部，不贴数字/小数点/单位
        el=re.sub(r'\s+(?<![\d.])1\s+(【IMG:)', r' \1', el)
        el=re.sub(r'(【IMG:[^】]+】)\s+1\s*$', r'\1', el)
        el=re.sub(r'(?<=[\u4e00-\u9fff°厘米cm])\s+1\s*$', '', el)
        el=el.strip()
        body=re.sub(r'【IMG:[^】]+】','',el).strip()
        has_img=bool(re.search(r'【IMG:',el))
        # 仅空元素或孤立页眉序号"1"/纯标点判残文；真数字选项(4/5/6/8/9…)保留
        if (not body or body=='1' or re.fullmatch(r'[、，,．。°]?',body)) and not has_img:
            empt.append(idx); el=''
        out.append(el)
    return json.dumps(out,ensure_ascii=False),empt

con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
plan=[]; guard=[]
for qid,files in sorted(ref.items()):
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not q: guard.append((qid,'不在库')); continue
    g=con.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
    a=con.execute('SELECT count(*) FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    m=con.execute('SELECT count(*) FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
    if g+a+m>0 or qid in EX:
        guard.append((qid,'护栏 G%d/A%d/M%d'%(g,a,m))); continue
    drop=sorted(set(files))
    old_imgs=re.findall(r'[^\s"\[\],]+\.png',q['images'] or '')
    new_imgs=[x for x in old_imgs if x not in drop]
    drop_in=[x for x in old_imgs if x in drop]
    new_stem=strip_adwords(strip_imgs(q['stem'],drop))
    new_opts,empt=clean_opts(q['options'],drop)
    new_ana=strip_adwords(strip_imgs(q['analysis'],drop))
    plan.append((q,drop_in,new_imgs,new_stem,new_opts,new_ana,empt))
con.close(); gc.collect()

print('处置题',len(plan),'护栏/跳过',len(guard))
for qid,why in guard: print('  跳过',qid,why)
tot_drop=sum(len(p[1]) for p in plan)
print('摘除广告图合计',tot_drop)
empty=[p[0]['id'] for p in plan if not p[2]]
print('摘后 images 空',len(empty),empty)
print('--- 样例前 8 ---')
for q,drop,ni,ns,no,na,empt in plan[:8]:
    print(q['id'],'rid',q['resource_id'],'drop',len(drop),'keep',len(ni),'| stem:',re.sub(r'\s+',' ',ns)[:70])
    print('     OPTS:',no,'空元素',empt)
print('--- 选项含广告题摘后 ---')
for q,drop,ni,ns,no,na,empt in plan:
    if q['options'] and any(d in (q['options'] or '') for d in drop):
        print(q['id'],'空元素',empt,'=>',no)

# 摘后一致性断言
WORDS=['考四大','找帅曹','曹老师','教思考','传方法','提分快']
res=[]
for q,drop,ni,ns,no,na,empt in plan:
    drop=set(drop)
    for fld,t in (('stem',ns),('options',no),('analysis',na)):
        for d in drop:
            if d in t: res.append((q['id'],fld,'残留广告文件',d))
        for w in WORDS:
            if w in re.sub(r'\s+','',t): res.append((q['id'],fld,'残文词',w))
    # 文本占位应与 ni 一致
    txt_imgs=set(re.findall(r'[^\s"\[\],]+\.png',(ns or '')+(no or '')+(na or '')))
    if txt_imgs!=set(ni): res.append((q['id'],'一致','占位/数组不符',sorted(txt_imgs^set(ni))))
print('=== 摘后一致性问题',len(res),'===')
for x in res[:30]: print(x)

if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd508w_ad_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,drop,ni,ns,no,na,empt in plan:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D508W-AD',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    detail='摘页眉广告横幅/人像二维码(md5同款)'
    sets='stem=?,options=?,analysis=?,images=?'; args=[ns,no,na,json.dumps(ni,ensure_ascii=False)]
    if empt:
        sets+=',opts_bad=1,txt_bad=1,txt_reason=?'; args.append('选项摘页眉广告后存在空/残缺元素(D508W)')
        detail+='; 选项残缺标 opts_bad 元素%s'%empt
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D508W-AD','FIX',detail,'d508w',ts))
    args.append(qid)
    w.execute(f'UPDATE questions SET {sets} WHERE id=?',args)
    print('已落盘',qid,'摘',len(drop),'留',len(ni),'坏选项',empt)
w.commit(); w.close(); print('备份',bk)
