# -*- coding: utf-8 -*-
"""把「卡密登录界面」一节插入《金老师网校-使用说明.docx》第一节末尾。"""
import os
import shutil
import time

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt
from docx.oxml.ns import qn

DOC = r'E:\jin\netclass\金老师网校-使用说明.docx'
IMG = r'E:\jin\netclass\data\export\卡密登录界面.png'
BAK = r'E:\jin\netclass\data\backup\金老师网校-使用说明_%s.docx' % time.strftime('%Y%m%d_%H%M%S')

shutil.copy2(DOC, BAK)
d = Document(DOC)

# 定位「关闭服务」那段，新内容插在它前面
anchor = None
for p in d.paragraphs:
    if p.text.strip().startswith('关闭服务'):
        anchor = p
        break
if anchor is None:
    raise SystemExit('没找到插入锚点（关闭服务那段）')


def move_before(par):
    anchor._p.addprevious(par._p)


def add(call):
    """新建段落/图片后立刻挪到锚点前面"""
    res = call()
    par = d.paragraphs[-1]
    move_before(par)
    return res if res is not None else par


def para(text, style='Normal', bold_prefix=None):
    def _f():
        p = d.add_paragraph(style=style)
        if bold_prefix and text.startswith(bold_prefix):
            r = p.add_run(bold_prefix)
            r.bold = True
            p.add_run(text[len(bold_prefix):])
        else:
            p.add_run(text)
        return p
    return add(_f)


para('卡密登录界面（买家入口 /redeem）', 'Heading 3')
para('这条通道给拼多多买家：付款后收到 12 位卡券码，在 /redeem 输码就进组卷页，'
     '按「城市 · 教材版本 · 年级 · 上册/下册」生成整套卷子——单元卷每章 2 份、期中 5 份、期末 5 份，'
     '生成后可在线预览、一键下载 Word 打印。买家不需要注册账号。')


def _pic():
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(IMG, width=Cm(15.2))
    return p


add(_pic)

para('界面分左右两栏，买家看到的就是这一屏：')
para('左栏是品牌说明：「金」标 + 「AI金老师网校」+ 大标题「整套试卷自动生成」，'
     '下面三条卖点——单元卷每章 2 份难度中等、期中 5 份期末 5 份难度拔高、生成后可预览并下载 Word。',
     'List Bullet')
para('右栏是输入区：标题「输入验证码」，说明「12 位卡券码直接复制粘贴，空格、横线不用管；输订单号也可以」，'
     '中间一个居中大输入框（占位示例 6979 0590 8531），下面一个「验证并进入组卷」按钮。', 'List Bullet')
para('输入框下方是售后行「码丢了或已用过？加微信 18676788150 补发」；最底部两个链接：'
     '老师 / 管理员登录、注册学员（这两个是给自用和内测的，买家不用点）。', 'List Bullet')

para('买家怎么用（五步）：', 'Normal')
para('① 打开 /redeem（本机是 http://127.0.0.1:8000/redeem，上线后是店铺首页给的地址）。', 'List Bullet')
para('② 把 12 位卡券码或订单条形码粘进输入框，点「验证并进入组卷」；空格和横线不用管。', 'List Bullet')
para('③ 进组卷页选年级、学期、教材版本，再勾要哪几套卷；卡密上绑了年级的，年级锁定不可改。', 'List Bullet')
para('④ 生成后先在线预览，满意再下载 Word（学生版直接印，答案版老师留底）。', 'List Bullet')
para('⑤ 次数用完后，同一个码还能再进来，页面只展示这个码之前生成的卷，随时回来重下。', 'List Bullet')

para('三种提示语分别是什么意思（客服话术照这个说）：', 'Normal')
para('「验证码或条形码不对」——号码输错，或这个码不在库里，让买家核对包装 / 短信上的 12 位。', 'List Bullet')
para('「这个卡密已作废，不能再生成」——老师端做过「作废」（一般是码被泄漏后退款），需要补发新码。', 'List Bullet')
para('「这个码的生成次数已经用完了」——不是报错：仍会进组卷页，只是只能看到已生成的卷，要更多得再买。', 'List Bullet')

para('注意：这一屏对买家不出现「卡密」两个字，统一叫「验证码 / 卡券码」，'
     '所以对外文档、客服话术都按「验证码」讲；「卡密」只在老师端 /teacher/codes 内部用。')

# 统一这段的字号/字体，跟文档其它正文一致（宋体 10.5 号）
for p in d.paragraphs:
    pass

d.save(DOC)
print('已保存', DOC)
print('备份', BAK)
print('段落数', len(d.paragraphs), '图片', len(d.inline_shapes))
