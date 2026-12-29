# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont

OUT = r'E:\jin\netclass\data\export\重解析能修好吗_审计_20261215.png'
W = 1560
F = r'C:\Windows\Fonts\msyh.ttc'
def f(sz): return ImageFont.truetype(F, sz)
NAVY=(18,50,92); INK=(30,30,30); GREY=(105,105,105); RED=(150,32,32); GREEN=(22,110,60)
BG=(255,255,255); CARD=(246,247,250); LINE=(206,210,219); BEIGE=(245,241,230)

W_ = 1560
img = Image.new('RGB', (W_, 2000), BG)
d = ImageDraw.Draw(img)

d.rectangle([0,0,W_,132], fill=(122,31,31))
d.text((60,26), '重解析能不能一键修好？审计结论：不能', font=f(42), fill=(255,255,255))
d.text((60,84), '2026-12-15  D402 重解析可行性审计（只读，未改库）  抽样 20 卷 / 跨 6 个年级 / 4 个学科',
       font=f(23), fill=(240,208,208))
y = 132

# KPI
d.rectangle([40,y+22,W_-40,y+150], fill=BEIGE, outline=(216,207,174))
cells=[('库内题数','496 题'),('重解析题数','562 题'),('结构变化','5 / 20 卷'),('禁跑卷已剔除','610 卷 / 44,862 题')]
cw=(W_-80)/4
for i,(a,b) in enumerate(cells):
    x=40+cw*i
    d.text((x+24,y+42),a,font=f(20),fill=(120,100,60))
    d.text((x+24,y+78),b,font=f(32),fill=(80,60,20))
    if i: d.line([x,y+36,x,y+134],fill=(214,204,168))
y += 172

def band(y, title, color=NAVY):
    d.text((40,y), title, font=f(27), fill=color)
    d.line([40,y+38,W_-40,y+38], fill=(225,225,225))
    return y+54

# 答案去向
y = band(y, '答案：库里多出来的，重跑会丢；引擎多出来的，库里没有', RED)
rows=[('库里已有答案、重解析变空','106 处','这些是后来补答案脚本补进去的，重跑就没了',RED),
      ('引擎新给出答案、库里为空','51 处','说明当初入库时答案段没抓全',GREEN),
      ('两边都有但内容不同','60 处','要逐条核对，可能一边错也可能两边都错',(120,90,20))]
yy=y
for a,b,c,col in rows:
    d.rectangle([40,yy,W_-40,yy+72], fill=CARD, outline=LINE)
    d.text((62,yy+16),a,font=f(23),fill=INK)
    d.text((62,yy+42),c,font=f(19),fill=GREY)
    d.text((W_-200,yy+22),b,font=f(24),fill=col)
    yy+=80
y = yy+18

# 题干
y = band(y, '题干：两个方向都有，不是单边变好', NAVY)
rows=[('库里更长、引擎更短','51 处','多为库内已清掉的页脚/噪声被引擎重新带回来'),
      ('引擎更长、库里更短','66 处','多为当初切题时吞掉了后半段'),
      ('长度接近、只差细节','90 处','空白、标点、公式写法差异')]
yy=y
for a,b,c in rows:
    d.rectangle([40,yy,W_-40,yy+66], fill=CARD, outline=LINE)
    d.text((62,yy+12),a,font=f(23),fill=INK)
    d.text((62,yy+38),c,font=f(19),fill=GREY)
    d.text((W_-200,yy+18),b,font=f(24),fill=NAVY)
    yy+=74
y = yy+18

# 结论
d.rounded_rectangle([40,y,W_-40,y+196], radius=10, fill=(252,246,240), outline=(226,206,190))
d.text((66,y+16), '结论：库里的内容 = 引擎输出 + 入库后处理 + 几十个清洗脚本的叠加', font=f(25), fill=(122,31,31))
d.text((66,y+52), '重解析只能回到第一层。它会丢掉后面所有加工，同时把当初吞掉的内容吐回来——', font=f(21), fill=INK)
d.text((66,y+82), '所以是双向混合，净收益不明，不能作为通用手段批量跑。', font=f(21), fill=INK)
d.text((66,y+118), '每卷都不同，只能逐卷判断：这就是「为什么修了几十次还是修不完」的机制原因。', font=f(21), fill=(122,31,31))
d.text((66,y+156), '本轮已加防护：口算题卡这类重跑必然归零的卷，从队列里剔除（610 卷 / 44,862 题）。', font=f(19), fill=GREY)
y += 210

d.rounded_rectangle([40,y,W_-40,y+162], radius=10, fill=(238,244,238), outline=(180,205,180))
d.text((66,y+16), '三条可走的路（每条都能用 Golden 集验收）', font=f(25), fill=(22,90,50))
d.text((66,y+54), '1  只重跑「结构变化且新题数明显更多」的卷（约 15%，估计 7,000 卷）——补欠切，风险最小',
       font=f(21), fill=INK)
d.text((66,y+86), '2  把 save_questions + 各清洗脚本收敛成一条可重放流水线，之后重解析才有意义',
       font=f(21), fill=INK)
d.text((66,y+118), '3  继续按缺陷形态批量修：锁定一种形态，全库一次扫完、一次修完、Golden 验收',
       font=f(21), fill=INK)
y += 178

img = img.crop((0,0,W_,y+40))
d2 = ImageDraw.Draw(img)
d2.text((40,y+6), 'E:\\jin\\netclass\\data\\export\\reparse_vs_lib_20261215.json', font=f(17), fill=(175,175,175))
img.save(OUT)
print('OK', img.size, OUT)
