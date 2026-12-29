# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
# 人工定性: qid -> (族, 档位, 说明)
TAG={
13604:('D37 宽扁几何压档','代码修','三图横向并排394×120被压0.85em，原图清晰，待放行分支'),
1868851:('M02 空白破图','回源/删','题干分式丢失，p36_4纯白破图，回源PDF核对分母'),
2136389:('D35尾标题+D15答案错配','剥标题/答案不可修','题干尾"三．去括号与添括号"模块标题；答案-10错配(应-5xy)'),
2141302:('D36 多空答案丢失','不可重组/删','多空推理，answer只摘末值∠DEB，余空答案在解析段'),
1667008:('D22 答案图占位','留档','根号答案值在图，文本层空分号，不可判读'),
1648094:('D31 指数拍平','回源核对','题干|a-b|2021/|c-a|2020指数拍平，analysis已是Unicode上标'),
1873639:('D7解析尾横幅+页眉碎片+M02','横幅页眉可剥','解析尾"题型十八 三元一次方程组"及下题粘连；题干"页"页眉+空白表图'),
2140742:('D16 选项尾解析图','可剥图','选项D尾混入答案B+详解截图142KB，解析文本层已完整'),
2147637:('D508 题干塌陷','删除','题干公式大面积塌陷残片，images=[]解析空，不可重建'),
2141497:('题面解析错位','不可重组/删','三问(1)(2)(3)掉到解析尾，题干只剩阅读材料；指数拍平'),
1861420:('题干/答案残缺','删除','被开方数丢失，answer只剩±，解析分式乱码，无图'),
2092222:('D28/D23 方程组分式拍平','回源核对/删','不等式组上下两行粘连，x≥m掉到尾部，答案残留分式3 3，无图'),
2149494:('题干/答案变量丢失','回源/删','逆命题题a=b、a+c=b+c字母变量全丢，无图，analysis末句有完整逆命题'),
2105588:('D508 动点大题塌陷错位','删除','数轴动点三问变量字母与条件句大面积塌陷，解析乱序粘连，不可重建'),
1873941:('解析错配(题干图≠解析方程组)','删除','题干图方程组与analysis方程组不一致，解析错挂他题，不可对齐'),
}
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
con.row_factory=sqlite3.Row
rows=[]
for qid,(fam,act,note) in TAG.items():
    r=con.execute('select * from questions where id=?',(qid,)).fetchone()
    if not r: print(qid,'NOT FOUND'); continue
    d=dict(r)
    rows.append([qid,d['resource_id'],d['qtype'],fam,act,note,
                 (d['stem'] or '')[:40],(d['answer'] or '')[:30],len(json.loads(d['images'] or '[]'))])
con.close()
os.makedirs(r'E:\jin\netclass\scratch\D38',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D38\D38_batch1.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','rid','qtype','族','档位','说明','stem_head','answer','nimg']); w.writerows(rows)
for x in rows: print(x[0],x[1],x[3],'->',x[4])
print('落盘',len(rows))
