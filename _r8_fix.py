import sys, re, json; sys.path.insert(0,r"E:\jin\netclass")
import db
M={"119":"a","120":"∠DEF＝26°","121":"EF","122":"b","123":"BF","124":"c","125":"c","126":"∠CFE",
   "128":"∠BFE＝∠DEF＝26°","129":"b","130":"∠CFG＝180°－2∠BFE","132":"ABCD","133":"AD∥BC",
   "134":"∠BFE＝∠DEF＝26°","135":"∠CFG＝180°－2∠BFE","136":"b","137":"∠EFG＝26°","138":"",}
stem_new="如图 a 是长方形纸带，∠DEF＝26°，将纸带沿 EF 折叠成图 b，再沿 BF 折叠成图 c，则图 c 中的 ∠CFE＝_______度\n【IMG:p742217_127.png】"
ana_new=("根据平行线的性质得出 ∠BFE＝∠DEF＝26°，进而根据图 b，折叠的性质得出 ∠CFG＝180°－2∠BFE，进而即可求解．\n"
"解：∵四边形 ABCD 是长方形，\n∴ AD∥BC，\n∴ ∠BFE＝∠DEF＝26°，\n"
"在图 b 中，∠EFG＝26°，∠EFG 处重叠了 2 层，\n在图 c 中，∠EFG＝26°，∠EFG 处重叠了 3 层，\n"
"∴ ∠CFE＝∠CFG－∠EFG＝180°－2∠BFE－∠EFG＝180°－3×26°＝102°．\n故答案为：102．")
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    conn.execute("drop table if exists _q2101929_bak")
    conn.execute("create table _q2101929_bak as select id,stem,analysis from questions where id=2101929")
    conn.execute("UPDATE questions SET stem=?,analysis=? WHERE id=2101929",(stem_new,ana_new)); conn.commit()
    r=conn.execute("select stem,analysis from questions where id=2101929").fetchone()
print("2101929 已修；残留 wmf:",r[0].count(".wmf")+r[1].count(".wmf"),"| 图:",r[0].count("【IMG:"))
