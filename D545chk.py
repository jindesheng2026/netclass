# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,glob,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
bk=sorted(glob.glob(os.path.join(config.DATA_DIR,'backup','d545_head_*')))[-1]
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
bad=[]; n=0
res=re.compile(r'https?://|www\.|^\d{1,2}/\d{1,2}$|加.{0,6}微信|扫码|老师微信|有限公司')
for f in glob.glob(os.path.join(bk,'*.json')):
    old=json.load(open(f,encoding='utf-8')); q=old['id']; n+=1
    r=db.execute("SELECT stem,analysis,answer FROM questions WHERE id=?",(q,)).fetchone()
    stem=r['stem']
    if len(re.findall(r'[一-龥]',stem))<4: bad.append((q,'中文不足'))
    if (r['answer'] or '')!=(old['answer'] or ''): bad.append((q,'ans变'))
    if (r['analysis'] or '')!=(old['analysis'] or ''): bad.append((q,'ana变'))
    for ln in stem.split('\n'):
        if res.search(ln.strip()) and not re.search(r'朋友圈|标点|添加了|饲喂|不像微信|微信一样|导语|填写|决赛|本文是',ln):
            bad.append((q,'残留:'+ln[:30])); break
print('校验',n,'异常',len(bad),bad[:20])
db.close()
