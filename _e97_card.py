# -*- coding: utf-8 -*-
"""D438 交付卡 v2（1240 宽，右对齐数字，压掉空白）"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1240, 520
BG = (247, 248, 250)
INK = (32, 36, 44)
GREY = (110, 118, 130)
ACC = (196, 48, 43)
OK = (22, 128, 92)
BLUE = (37, 82, 156)

FP = r"C:\Windows\Fonts\msyh.ttc"
FPB = r"C:\Windows\Fonts\msyhbd.ttc"
def f(sz, b=False):
    return ImageFont.truetype(FPB if b else FP, sz)

img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)

def wrap(text, font, maxw):
    out, line = [], ''
    for ch in text:
        if ch == '\n':
            out.append(line); line = ''; continue
        t = line + ch
        if d.textlength(t, font=font) > maxw:
            out.append(line); line = ch
        else:
            line = t
    if line:
        out.append(line)
    return out

def para(x, y, text, font, maxw, color=INK, lh=None, gap=0):
    lh = lh or int(font.size * 1.6)
    for ln in wrap(text, font, maxw):
        d.text((x, y), ln, font=font, fill=color)
        y += lh
    return y + gap

d.rectangle([0, 0, W, 80], fill=(29, 33, 41))
d.text((40, 18), u"D438  指数解析错误  #1763644", font=f(32, True), fill=(255, 255, 255))
tw = d.textlength(u"全库回原卷核验 · 2026-12-15", font=f(18))
d.text((W - 40 - tw, 32), u"全库回原卷核验 · 2026-12-15", font=f(18), fill=(190, 196, 205))

LX, LW = 40, 366
MX, MW = 430, 432
RX, RW = 900, 300

# 左
y = 100
d.text((LX, y), u"① 老师报的题", font=f(23, True), fill=ACC); y += 40
y = para(LX, y, u"#1763644　《专项06-平方根与立方根》九年级数学·解答", f(15), LW, GREY, lh=23, gap=8)
d.text((LX, y), u"修复前（库里）", font=f(15), fill=GREY); y += 24
y = para(LX + 10, y, u"…那么 x2022 ﹣ y2022 ＝ ．", f(21), LW - 10, ACC, lh=30, gap=4)
d.text((LX, y), u"修复后（回原卷核对）", font=f(15), fill=GREY); y += 24
y = para(LX + 10, y, u"…那么 x^(2022) ﹣ y^(2022) ＝ ．", f(21), LW - 10, OK, lh=30, gap=10)
y = para(LX, y, u"读作 2022 次方；原读 x 乘 2022。答案 0．自洽。", f(14), LW, INK, lh=22, gap=14)
d.line([(LX, y), (LX + LW, y)], fill=(214, 218, 226)); y += 14
d.text((LX, y), u"定性：存量数据被拍平，非 PDF 公式层", font=f(17, True), fill=BLUE); y += 32
for t in (u"· 原卷取文本就是 x^(2022)（subsup 两模式一致）",
          u"· 现行引擎重解析同卷 53 题 → 仍输出 x^(2022)",
          u"· 历史批量脚本拍平，管线今天不再犯"):
    y = para(LX, y, t, f(14), LW, INK, lh=22, gap=2)

# 中
y2 = 100
d.text((MX, y2), u"② 全库同扫（两次纠口径）", font=f(23, True), fill=BLUE); y2 += 42
def kv(y, a, b, col, bf=16):
    d.text((MX, y), a, font=f(14), fill=INK)
    fb = f(bf, True)
    tw2 = d.textlength(b, font=fb)
    d.text((MX + MW - tw2, y - 2), b, font=fb, fill=col)
    return y + 30

for a, b in ((u"SQL 粗筛「字母 + 四位年份」", u"10,959 行"),
             (u"假命中（图片名 p1920 等）", u"10,929 题"),
             (u"剔【IMG:…】标记后", u"746 题 / 522 卷"),
             (u"加「）20xx」括号指数", u"122 题 / 228 处")):
    y2 = kv(y2, a, b, ACC)
y2 += 4
d.line([(MX, y2), (MX + MW, y2)], fill=(214, 218, 226)); y2 += 12
for a, b in ((u"上标还原 · 备份 _d438_bak", u"122 题 / 228 处"),
             (u"下标还原 · 备份 _d438_sub_bak", u"302 题 / 527 处"),
             (u"源头本就普通数字 → 不动", u"184 题"),
             (u"源卷定位不到 → 原样", u"156 题"),
             (u"修复后残余上标缺陷", u"0")):
    col = OK if (a.startswith(u"上标") or a.startswith(u"下标") or a.endswith(u"缺陷")) else GREY
    y2 = kv(y2, a, b, col)
y2 += 6
y2 = para(MX, y2, u"渲染侧新增 _suprun：连续 ≥2 位上标合成 <sup>，单个 ²／³ 不动；"
                  u"影响 1,723 题（科学记数法 10¹⁴ 等）", f(14), MW, GREY, lh=22)

# 右
y3 = 100
d.text((RX, y3), u"③ 判据与验收", font=f(23, True), fill=OK); y3 += 40
for i, t in enumerate((u"取「字母／）+ 四位年份」位置，前 5 字符（抹平上下标）当指纹",
                       u"到源卷按指纹比对上标／下标／普通数字",
                       u"只还原源头确为上下标的位置；年份编号不动",
                       u"源卷找不到同上下文 → 原样（宁漏不误）",
                       u"禁用「字母+数字→上标」正则批量转（24z）"), 1):
    y3 = para(RX, y3, u"%d %s" % (i, t), f(14), RW, INK, lh=21, gap=4)
y3 += 6
d.line([(RX, y3), (RX + RW, y3)], fill=(214, 218, 226)); y3 += 12
for t in (u"Golden 真值 10/10", u"基线 34,699 卷 0 变化", u"池量 664,272 不变",
          u"txt_bad 在池 0；全库 1,148,277", u"/q/1763644 输出 <sup>2022</sup>"):
    y3 = para(RX, y3, u"· " + t, f(14), RW, INK, lh=21, gap=2)
y3 += 8
y3 = para(RX, y3, u"回滚：按 id 从 _d438_bak / _d438_sub_bak 覆盖 stem_old，"
                   u"删 _suprun 调用后重启", f(13), RW, GREY, lh=19)

out = r"E:\jin\netclass\data\export\D438_指数解析错误_2026-12-15.png"
img.save(out)
print('saved', img.size)

