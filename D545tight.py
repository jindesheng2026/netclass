# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
# 公司实体名整行
COMP=re.compile(r'(有限公司|教育科技|科技(北京)?公司|信息技术有限公司|文化传播)')
# 纯品牌名整行(无其他题干内容)
BRAND=re.compile(r'^\s*(学而思培优|学而思|作业帮|新东方在线|猿辅导|高途课堂|掌门一对一|学霸君|小猿搜题|菁优网|组卷网)\s*$')
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id rid,stem FROM questions WHERE pickable=1").fetchall()
comp=[]; brand=[]
for r in rows:
    lines=(r['stem'] or '').split('\n')
    cb=[l.strip() for l in lines if COMP.search(l)]
    bb=[l.strip() for l in lines if BRAND.match(l)]
    if cb: comp.append((r['id'],r['rid'],cb))
    if bb: brand.append((r['id'],r['rid'],bb))
print('公司实体行',len(comp),' 纯品牌行',len(brand))
print('--- 公司 ---')
for h in comp[:20]: print(h)
print('--- 品牌 ---')
for h in brand[:20]: print(h)
db.close()
