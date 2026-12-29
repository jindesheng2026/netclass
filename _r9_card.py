from PIL import Image, ImageDraw, ImageFont
F=r"C:\Windows\Fonts\msyh.ttc"
def f(s,b=False): return ImageFont.truetype(F,s,index=0)
W=1560
def wrap(d,t,ft,mw):
    out=[];line=""
    for ch in t:
        if d.textlength(line+ch,font=ft)<=mw: line+=ch
        else: out.append(line); line=ch
    if line: out.append(line)
    return out
BL=[
 ("① #2127765  分式全丢 + 答案是页眉",
  [("×  按一定规律排列的数依次为：-a，a³，-a5，a7，… \\n答案：页第三章代数式（6类压轴题专练）  ← 页眉当答案","#9d2f2f"),
   ("√  -a/2，a^3/3，-a^5/4，a^7/5，… \\n答案：a^19/11","#1d6b45")]),
 ("② #2096843  题干只剩一句方法提示",
  [("×  stem：判断整式的项时，不要忘记各项前面的符号… ← 这是提示语，题目没了","#9d2f2f"),
   ("√  已知整式 -5x^2y^(m+1)+xy^2-3x^3-6 是六次四项式，且 3x^(2n)y^(5-m) 次数相同 (1)求 m,n (2)按 x 降幂重排","#1d6b45")]),
 ("③ #2105850  解集被抽空 + 解析符号自相矛盾",
  [("×  已知 是二元一次方程… ← 大括号 x=2a,y=b 丢了；解析前半写 4a-5b＝7，后半写 4a-5b＝﹣7","#9d2f2f"),
   ("√  已知 x=2a，y=b 是 2x-5y+7=0 的一个解，则 9-8a+10b=__ \\n解析：4a-5b=-7 → 9+14=23","#1d6b45")]),
 ("④ #1871676  新运算符号 ⊕ 被抽掉",
  [("×  a b = a(a-b)+1 … 如 25 = 2×(2-5)+1 … 3 x <13","#9d2f2f"),
   ("√  a⊕b=a(a-b)+1 … 如 2⊕5=2×(2-5)+1=-5 … 3⊕x<13 的解集为（　）  A. x>-1","#1d6b45")]),
 ("⑤ #1880165  四个大括号方程组被拍平堆在题尾",
  [("×  下列方程组中，① ，② ，③ ，④ 属于…的有 \\n尾部：y=z+1 y=3 2x+3y=5 x+2y=-1；选项D 变成「4 个 {x = 4 1」","#9d2f2f"),
   ("√  ① 2x-y=1，y=z+1；② x=0，y=3；③ x-y=0，2x+3y=5；④ x^2+y=1，x+2y=-1 \\n选项复原「1/2/3/4 个」，答案 B","#1d6b45")]),
 ("⑥ #1852539  解析整段串题 + 选项D混入题干图",
  [("×  天平题，解析却在讲「①二元一次②一元二次③一元一次」，后面还接「巩固训练 去分母…」；选项D 尾部挂着 p731857_p3_1.png","#9d2f2f"),
   ("√  解析按天平两次称量重写：a+c=b+c → 同时去掉△ → a=b，选 A；选项D 图移除","#1d6b45")]),
]
def draw():
    H=200; tmp=Image.new("RGB",(W,4000)); d0=ImageDraw.Draw(tmp)
    for _,pairs in BL:
        for t,_c in pairs: H+=len(wrap(d0,t,f(21),W-150))*30+30
        H+=70
    im=Image.new("RGB",(W,H+520),"#f7f5ef"); d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,96],fill="#123a5e")
    d.text((36,24),"解析错误 六题修复 · 2026-12-14",font=f(34,True),fill="white")
    d.text((36,66),"分式/大括号/新运算符号丢失 · 答案是页眉 · 解析串题",font=f(19),fill="#a8c6e0")
    y=120
    for title,pairs in BL:
        d.text((36,y),title,font=f(25,True),fill="#123a5e"); y+=42
        for t,c in pairs:
            ls=wrap(d,t,f(21),W-150); h=len(ls)*31+22
            d.rounded_rectangle([36,y,W-36,y+h],8,fill=("#fff0ee" if c=="#9d2f2f" else "#eef7f1"),outline=c,width=2)
            yy=y+10
            for ln in ls:
                d.text((54,yy),ln,font=f(21),fill=c); yy+=31
            y+=h+9
        y+=10
    k=[("6","已修题"),("1","答案是页眉"),("4","解析串题"),("6","方向可判")]
    w=(W-72-3*14)//4
    d.rounded_rectangle([36,y,W-36,y+126],10,fill="#123a5e")
    for i,(v,lb) in enumerate(k):
        cx=48+i*(w+14); d.text((cx+10,y+20),v,font=f(34,True),fill="#ffd966"); d.text((cx+10,y+70),lb,font=f(19),fill="white")
    y+=146
    d.rounded_rectangle([36,y,W-36,y+120],10,fill="#fdf3dd",outline="#d9a441",width=2)
    d.text((54,y+14),"共性：这六题全是「抽取层结构丢失」，不是个别错字 ——",font=f(19),fill="#6b4b12")
    d.text((54,y+46),"分式竖排、方程组大括号、⊕ 这类特殊运算符，PDF 文本层直接塌成空格或半角。",font=f(19),fill="#6b4b12")
    d.text((54,y+78),"答案栏吃进页眉、解析串到邻题，则说明切分点压在页边界上。",font=f(19),fill="#6b4b12")
    y+=140
    d.text((36,y),"E:\\jin\\netclass\\data\\export\\解析错误_六题_20261214.png",font=f(16),fill="#8a8574")
    return im.crop((0,0,W,y+40))
im=draw(); o=r"E:\jin\netclass\data\export\解析错误_六题_20261214.png"; im.save(o); print(o,im.size)
