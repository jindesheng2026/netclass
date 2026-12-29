# -*- coding: utf-8 -*-
import sqlite3, os, csv, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
rows=[
 ("1843835","731399","5","choice","解析错误(库内ans=B错)","选项四支重建+ans→C+解析按等式性质重写，剔除大米袋他题解析","C","已回源修复"),
 ("2152776","740876","3","solve","题干混入广告或其他","answer 清广告 xkb1.com/＞＞＞＜＜/他题答案/悬空【IMG】，仅留“相反”；analysis 空保留","相反","已回源修复"),
 ("1872063","732644","10","choice","题干混入广告","stem 去水印“初中同步资料请加微93943383”；选项/答案D/解析本就正确","D","已回源修复"),
 ("1842114","731183","3","choice","解析错配书店购书题","题干七式还原+选项 4/5/6/7 重建+解析按代数式定义重写；清误挂残图 p1_1/p1_2","A","已回源修复"),
 ("1846369","731555","10","fill","题干字母丢失+答案残文","题干还原 −9x²y+36xy²−3xy 提 −3xy；answer=3x−12y+1；解析清残文","3x−12y+1","已回源修复"),
 ("1842510","731198","3","solve","答案解析整段错配新定义*题","上标还原 |2m+3|；answer=−2；解析按一元一次方程定义重写","−2","已回源修复"),
 ("1843512","731273","3","solve","答案解析整段错配好姊妹数对","上标还原 |2m+3|；answer=−2；解析同 #1842510 重写","−2","已回源修复"),
 ("2105465","739730","43","choice(原库solve)","选项分数散落+解析混入化简分数他题残文","题型校正 choice；选项 1/12、3/12、1/15、5/15 重建；ans=B；解析按有限小数重写；清图","B","已回源修复"),
 ("2104615","743205","8","choice","答案在题干(用户标注)","回源 docx 逐图核对：题干四说法/选项 1·2·3·4 个/答案 C/解析与原卷一致，075=1/3、076=40s、079=40/103、080 地板图均为条件图，未见答案混入题干，保留现状","C","回源无异状"),
]
out=os.path.join(ROOT,"data","export","_r99_D487坏题处置台账_20261216.csv")
with open(out,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f)
    w.writerow(["id","rid","seq","qtype","原报类别","处置","答案","状态"])
    w.writerows(rows)
print("saved",out,"rows",len(rows))

# 备份表落库条数
b=cur.execute("SELECT COUNT(*) FROM _r99_bak").fetchone()[0]
print("_r99_bak 备份条数",b)
con.close()
