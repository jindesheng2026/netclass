# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
W, H = 1400, 1820
BG, INK, SUB, ACC, WARN = (250, 250, 247), (28, 30, 36), (110, 116, 128), (28, 106, 200), (196, 92, 40)
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
F = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", s)
title, h1, h2, body, kpi, small = F(44), F(30), F(24), F(21), F(52), F(18)

d.rectangle([0, 0, W, 128], fill=(24, 40, 72))
d.text((56, 34), "统一质检 · 第二轮收尾", font=title, fill=(255, 255, 255))
d.text((56, 92), "闸门落地 · FIG 标签 · 图片目录错位 · 折叠族实测     2026-12-14", font=small, fill=(190, 202, 225))

KPI = [("35 条", "规则合并（单一事实源）", ACC), ("5,054", "FIG 标签修净", ACC),
       ("52,794", "错位图补回（张）", (24, 130, 96)), ("2,034", "缺图残留（原 54,828）", WARN)]
x0, y0, bw, bh, gap = 56, 168, 316, 150, 20
for i, (n, lab, col) in enumerate(KPI):
    x = x0 + i * (bw + gap)
    d.rounded_rectangle([x, y0, x + bw, y0 + bh], 14, fill=(255, 255, 255), outline=(224, 226, 232), width=1)
    d.text((x + 24, y0 + 22), n, font=kpi, fill=col)
    d.text((x + 24, y0 + 100), lab, font=small, fill=SUB)

y = 372
def block(head, lines, color=INK):
    global y
    d.text((56, y), head, font=h1, fill=color); y += 52
    for ln in lines:
        parts = ln.split("|")
        d.text((72, y), "·", font=body, fill=SUB)
        d.text((96, y), parts[0], font=body, fill=INK)
        if len(parts) > 1:
            d.text((96 + d.textlength(parts[0], font=body) + 10, y), parts[1], font=body, fill=WARN)
        y += 38
    y += 26

block("一、闸门已落代码", [
    "ingest.save_questions 在 [qgate] 之后新增 [qcrules]|开关 settings.qcrules_on",
    "out 类置 pickable=0 + txt_reason；type 类改 qtype|auto 类先修再入库；flag 类写 quality_flags",
    "auto 修复函数不能放在带 argparse 的脚本里|否则 import 会解析 sys.argv 并停在交互",
])
block("二、FIG 标签（图在盘上却不渲染）", [
    "render_q 只认【IMG:，历史搬图留下的【FIG: 一律不画|等于页面丢图",
    "全库 5,054 行 stem 5,053 / options 1|replace 一次修净，复核 0",
    "抽 3 题跑 render_q|均正常出 <img>",
])
block("三、图片目录错位（本轮最大发现）", [
    "全库 313.5 万个图标记，实测缺 54,828 张|analysis 30,201 / answer 24,243",
    "根因不是图没了，是文件落在别的卷目录|搬图按答案卷命名 p<源rid>_序号.png",
    "按文件名前缀找源卷目录，复制回本题卷|补回 52,794 张",
    "缺图 54,828 → 2,034|残留是彻底无图，需回原卷裁",
])
block("四、IMG 断头标签（已扩字段，未批修）", [
    "断头不只出现在题干，analysis 1,610 / answer 146 / stem 112|共 1,868 行",
    "形态：【IMG:p_154. + 换行 + 正文 + 下一个【IMG:|一个标签吞掉整段后文",
    "不批量修：只补 】 会切走正文，删半截会连图一起丢|需逐条核对文件名在盘与否",
])
block("五、折叠/纸片族 456 条 —— 不建议一刀切", [
    "分层：pdf 256 / docx 177 / doc 23|另有 23 条是讲义段落",
    "doc/docx 无图可裁（本机无 LibreOffice）|历史已验证不可转",
    "PDF 实测 6 例：成功 2 例、带内 0 张 3 例、定位失败 1 例|自动定位成功率约 1/3",
    "配错图 = 直接制造「图和文字不匹配」|与 §157 同族",
])
d.rounded_rectangle([56, y + 6, W - 56, y + 132], 12, fill=(255, 246, 238), outline=(235, 205, 180), width=1)
d.text((80, y + 22), "建议路径（等你拍板）", font=h2, fill=WARN)
d.text((80, y + 60), "A 对照卡：按卷出「候选裁图 + 原卷页截图」，你看一眼再落（推荐）", font=body, fill=INK)
d.text((80, y + 96), "B 先出池：doc/docx 200 条 + 讲义段 23 条直接出池，PDF 256 条留待逐卷", font=body, fill=INK)

d.text((56, H - 46), "E:\\jin\\netclass  ·  台账：data\\export\\统一质检_收尾_20261214.csv", font=small, fill=SUB)
p = r"E:\jin\netclass\data\export\统一质检_收尾_20261214.png"
img.save(p, optimize=True)
print(p, img.size)
