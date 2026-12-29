from PIL import Image, ImageDraw, ImageFont
F=r"C:\Windows\Fonts\msyh.ttc"
def f(s): return ImageFont.truetype(F,s)
W=1560; PAD=46
cards=[
("#2149265",[
 ("T","苏科七下·期中易错题 变式3-3（Wi-Fi 密码规律题）"),
 ("X","stem 里 WiFi 图标被拆成「W i - F i」，还夹着「网 络」断字、「最后两被隐藏」缺「位」"),
 ("_","      analysis 里「= 28 = 42 +」公式全散架，末尾只剩「+ = + = 28 + 42 = 70」"),
 ("V","stem 改为纯文字：Wi-Fi、网络、最后两位；答案 70 不变"),
 ("_","analysis 按 a⊕b⊕c = (a×b)(a×c)(a×(b+c)) 重写：28=7×4、42=7×6 → 7×(4+6)=70"),
]),
("#2123603",[
 ("T","人教版·专题11 平方根立方根解方程 第36题"),
 ("X","stem 的分式 1/27 拍平成「1 … 27」，末尾还挂着「3 3」"),
 ("_","      answer 变「x = ，或 x = -  2 2」（3/2 只剩两个 2）"),
 ("_","      analysis「x² =」分母丢、「x = ± 3 3」，还混进页脚「初中同步资料请加微信93943383」"),
 ("V","(1) 4x^2-9 = 0 → x^2 = 9/4 → x = ±3/2；(2) (1/27)(x-1)^3 = -1 → (x-1)^3 = -27 → x = -2"),
 ("_","answer / analysis 全部按 / 分式 + ^ 指数重写，页脚清除"),
]),
("#2150563",[
 ("T","上海六年级下期末 第17题（百题大通关）"),
 ("X","stem 只剩「不等式 ≤ 0 的非负整数解是」—— 不等式左边 (2x-5)/2 整段丢失"),
 ("_","      answer 还混进了「【知识点】求一元一次不等式的整数解」，analysis 为空"),
 ("V","(2x-5)/2 ≤ 0 的非负整数解是____；answer 校正为「0，1，2」"),
 ("_","analysis 补：两边同乘 2 → 2x-5 ≤ 0 → x ≤ 5/2 → 0，1，2"),
]),
("#1865788",[
 ("T","沪教五四制七下·第02讲一元一次不等式 典例4"),
 ("X","stem「若 3-4x6-5n > 2」—— 指数 ^(6-5n) 的括号和指数位全丢，读成「x6-5n」"),
 ("_","      analysis 末尾挂着页脚图 p732396_p8_3.png（微信二维码）"),
 ("V","3-4x^(6-5n) > 2 是一元一次不等式，则 n = 1（由 6-5n = 1）"),
 ("_","analysis 顺序理顺、页脚图摘除"),
]),
]
HDR=96
im=Image.new("RGB",(W,3600),"#ffffff"); d=ImageDraw.Draw(im)
d.rectangle([0,0,W,HDR],fill="#12325a")
d.text((PAD,26),"解析错误 四题 · 原卷核对与修复（2026-12-14）",font=f(34),fill="#ffffff")
y=HDR+34
fB=f(20); fT=f(23)
for t,rows in cards:
    d.rectangle([PAD,y,W-PAD,y+44],fill="#e8effa")
    d.text((PAD+16,y+9),t,font=f(25),fill="#12325a"); y+=44+10
    for k,v in rows:
        if k=="T":
            d.text((PAD+14,y),v,font=fT,fill="#5a4a2a"); y+=33
        elif k=="_":
            d.text((PAD+130,y),v,font=fB,fill="#333333"); y+=29
        else:
            lab="修前 ×" if k=="X" else "修后 √"
            d.text((PAD+10,y),lab,font=f(21),fill=("#b3261e" if k=="X" else "#1a7f37"))
            d.text((PAD+130,y),v,font=fB,fill="#333333"); y+=29
    y+=12
y+=8
d.rounded_rectangle([PAD,y,W-PAD,y+96],12,fill="#f5f1e6",outline="#d8cfae")
d.text((PAD+20,y+12),"本批共同根因：分式与指数被拍平成散落数字（3/2 → 「3 3」、1/27 → 「1 … 27」、",font=f(22),fill="#7a4a00")
d.text((PAD+20,y+50),"x^(6-5n) → 「x6-5n」），外加页脚文字/二维码混入上标丢失候选清单 4,267 处",font=f(19),fill="#7a4a00")
y+=120
im.crop((0,0,W,y+PAD)).save(r"E:\jin\netclass\data\export\解析错误_四题_20261214.png")
print("saved",(W,y+PAD))
