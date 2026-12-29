from PIL import Image, ImageDraw, ImageFont
F=r"C:\Windows\Fonts\msyh.ttc"
def f(s,b=False): return ImageFont.truetype(F,s,index=0)
W=1440
def wrap(d,t,ft,mw):
    out=[];line=""
    for ch in t:
        if d.textlength(line+ch,font=ft)<=mw: line+=ch
        else: out.append(line); line=ch
    if line: out.append(line)
    return out
rows=[]
def block(title,pairs,kpi):
    rows.append(("H",title,pairs,kpi))
rows.append(("TOP","",""))
block("① #2101929  题干里 8 个 WMF 公式图只有 9×10 像素",[
 ("×  如图【9×10】是长方形纸带，【58×13】，将纸带沿【19×12】折叠成图【9×13】，再沿【17×11】折叠成图【8×10】，则图【8×10】中的【45×13】_______度",
  "#9d2f2f"),
 ("√  如图 a 是长方形纸带，∠DEF＝26°，将纸带沿 EF 折叠成图 b，再沿 BF 折叠成图 c，则图 c 中的 ∠CFE＝_______度",
  "#1d6b45"),
],("8","个 WMF","9×10","像素级","102","度（未改）"))
block("② #1651296  512×448 画布只装了「−3」",[
 ("×  【IMG:p731756_191.png】 512×448，内容只占中间 375×275 → 行内缩到 30px 高，字看不清；解析里又重复贴了 2 次同一张",
  "#9d2f2f"),
 ("√  【IMG:p731756_191_trim.png】 375×275 贴边裁净，题干与解析三处统一指向这张",
  "#1d6b45"),
],("4","处引用","512→375","画布","3→1","同图"))
def draw():
    im=Image.new("RGB",(W,2600),"#f7f5ef"); d=ImageDraw.Draw(im)
    y=0
    d.rectangle([0,0,W,96],fill="#123a5e")
    d.text((36,26),"「图小」两题修复 · 2026-12-14",font=f(34,True),fill="white")
    d.text((36,66),"WMF 公式图 9×10 / 大留白画布 → 文字化 + 贴边裁",font=f(19),fill="#a8c6e0")
    y=120
    for l in rows[1:]:
        _,t,pairs,kpi=l
        d.text((36,y),t,font=f(25,True),fill="#123a5e"); y+=44
        pad=18; bh=[]
        for txt,col in pairs:
            lines=wrap(d,txt,f(20),W-120); bh.append(len(lines)*30+22)
        bw=W-72
        d.rounded_rectangle([36,y,W-36,y+16],6,fill="#e6e1d4")
        y+=14
        for (txt,col),h in zip(pairs,bh):
            bg="#fff0ee" if col=="#9d2f2f" else "#eef7f1"
            d.rounded_rectangle([36,y,bw+36,y+h],8,fill=bg,outline=col,width=2)
            yy=y+10
            for ln in wrap(d,txt,f(20),W-120):
                d.text((54,yy),ln,font=f(20),fill=col); yy+=30
            y+=h+10
        y+=6
        x=36
        for lab in ("需修","处","命中题","篇幅"):
            pass
        y+=8
    # KPI
    k=[("2","已修题"),("27,742","处 ≤20×20"),("3,473","题（抽 6,000）"),("9,001","含 WMF 的题")]
    w=(W-72-3*14)//4
    d.rounded_rectangle([36,y,W-36,y+128],10,fill="#123a5e")
    for i,(v,lb) in enumerate(k):
        cx=48+i*(w+14)
        d.text((cx+10,y+22),v,font=f(34,True),fill="#ffd966")
        d.text((cx+10,y+72),lb,font=f(19),fill="white")
    y+=148
    d.rounded_rectangle([36,y,W-36,y+150],10,fill="#fdf3dd",outline="#d9a441",width=2)
    d.text((54,y+14),"判据：WMF 公式图宽高都 ≤20px（原始分辨率），放大即糊 → 只能回原卷重取或改文字；",font=f(19),fill="#6b4b12")
    d.text((54,y+46),"大画布小内容（非白内容框 < 画布 60%）→ 贴边裁，不动像素。",font=f(19),fill="#6b4b12")
    d.text((54,y+84),"docx 卷可用 Word COM → PDF（本机 Word 12.0）再 200dpi 裁图，比 PIL 放大 WMF 清晰。",font=f(19),fill="#6b4b12")
    y+=170
    d.text((36,y),"E:\\jin\\netclass\\data\\export\\图小_两题_20261214.png",font=f(16),fill="#8a8574")
    return im.crop((0,0,W,y+40))
im=draw()
o=r"E:\jin\netclass\data\export\图小_两题_20261214.png"; im.save(o); print(o, im.size)
