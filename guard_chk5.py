# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
def col(tbl,col):
    try: return {r[0] for r in con.execute(f'SELECT {col} FROM {tbl}')}
    except Exception as e: print(tbl,col,'ERR',e); return set()
gt=col('golden_truth','qid'); mb=col('manual_block','qid'); an=col('answers','question_id')
EX={1203066,1202862,1048129,143400,807060}
FIX=[1734334,1838170,1839739,1849696,1861651,1862341,1952448,1957891,2125895,2188857,2192379,2192387,2192888,2205416,2205421,2205432,2205434,2205435,2211350,2227076,2258911,2259128,2259134,2259491]
for q in FIX:
    f=('GT' if q in gt else '-'),('MB' if q in mb else '-'),('ANS' if q in an else '-'),('EX' if q in EX else '-')
    if any(x!='-' for x in f): print('HIT',q,f)
print('checked',len(FIX))
con.close()
