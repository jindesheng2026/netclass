# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont

W = 1560
M = 60


def F(sz, b=False):
    return ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc" if b else r"C:\Windows\Fonts\msyh.ttc", sz)


f_h, f_s, f_b, f_m = F(44, True), F(30, True), F(27), F(25)
blocks = []


def b(t, c=(51, 65, 85)):
    blocks.append(("b", t, c))


def s(t, c=(120, 53, 15)):
    blocks.append(("s", t, c))


def gap(n=8):
    blocks.append(("g", "", n))


b("184 处「都像答案但不同」，逐个回原卷核完了。结论和前几次不一样：大部分不是错题。")
gap(6)
s("一、40 处（22%）只是写法不同，不是错答案", (153, 27, 27))
b("库里是规范形态，沙盒是原始形态，归一化后完全相同：")
b("    (a-1)(a⁴+a³+a²+a+1)   vs   (a-1)(a^4+a^3+a^2+a+1)")
b("    45°                vs   45^°")
b("    8/3π                   vs   (8)/(3)π")
b("    2^2018π            vs   2^2018π（上标写法）")
b("→ 之前把这类排版差异当成「答案错」，反复报、反复修不完，根子就在这里。")
gap(6)
s("二、144 处是真差异，而且错位是双向的", (30, 64, 175))
b("去原卷取该题后面的内联【答案】当真值比对：  = 库值 38 处 ｜ = 沙盒值 37 处 ｜ 两边都不是 69 处")
b("逐卷方向还不一样：739475 库对 9 / 盒对 1；26255 库对 1 / 盒对 7；26269 库对 0 / 盒对 5")
b("→ 「库一定对」「沙盒一定对」都不成立，整类替换或整类清空都会改错。")
gap(6)
s("三、69 处「抽不准」暴露的是抽取方式，不是数据", (6, 95, 70))
b("现在取真值是「定位题干 → 往后 200 行找【答案】」，题目与内联答案没有按题号分区：")
b("    3√(34) 被抽成 3√(34) 12 ｜ b²=4ac 被抽成 b^2=4ac 16 —— 都串到了下一题")
b("正确修法在引擎层：内联【答案】只在本题区间内取，区间终点 = 下一题题干行。")
gap(6)
s("四、本轮处置：这一批 0 条自动写入", (22, 78, 99))
b("抽不准占 37%，批量回写一定把对的改错。D408 那 9 条已落库，属于另一类（库值是硬垃圾、沙盒值正常）。")
b("已写进规则 §D409：先归一化 → 仍不同才取真值 → 真值越界判抽不准 → 按卷判方向，不做全局替换。")
gap(10)
s("下一步：修引擎「内联答案按题号分区」，修完这批可用「真值 = X」直接判定，不必再猜。", (153, 27, 27))

hh = 86 + 26 + M
for kind, t, c in blocks:
    if kind == "g":
        hh += int(c) + 18
    elif kind == "s":
        hh += 54
    else:
        avail = W - 2 * M - 16
        hh += max(1, int(f_b.getlength(t) / avail) + 1) * 42 + 6

img = Image.new("RGB", (W, int(hh)), (255, 255, 255))
d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, 86], fill=(23, 37, 84))
d.text((M, 18), "184 处「答案错位」逐个核完 · D409", font=f_h, fill=(255, 255, 255))
y = 86 + 26
for kind, t, c in blocks:
    if kind == "g":
        y += int(c) + 18
        continue
    if kind == "s":
        d.text((M, y), t, font=f_s, fill=c)
        y += 54
        continue
    avail = W - 2 * M - 16
    line = ""
    for ch in t:
        if f_b.getlength(line + ch) > avail:
            d.text((M + 8, y), line, font=f_b, fill=c)
            y += 42
            line = ch
        else:
            line += ch
    if line:
        d.text((M + 8, y), line, font=f_b, fill=c)
        y += 42
    y += 6

out = r"data\export\答案错位核对_D409_20261215.png"
img.save(out)
print(out, img.size, y)
