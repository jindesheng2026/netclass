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
for q in (1199456,1266702,1266731,1272844,1357668):
    print(q,('GT' if q in gt else '-'),('MB' if q in mb else '-'),('ANS' if q in an else '-'),('EX' if q in EX else '-'))
con.close()
