# -*- coding: utf-8 -*-
"""全局配置"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
DB_PATH = os.path.join(DATA_DIR, 'app.db')
MEDIA_DIR = os.path.join(DATA_DIR, 'media')
CACHE_DIR = os.path.join(DATA_DIR, 'cache')
RESOURCE_ROOT = r'D:\资料库'
TEACH_ROOT = os.path.join(RESOURCE_ROOT, '01 教学资源')
SECRET_FILE = os.path.join(DATA_DIR, 'secret.key')

for _d in (DATA_DIR, MEDIA_DIR, CACHE_DIR):
    os.makedirs(_d, exist_ok=True)

GRADES = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级',
          '七年级', '八年级', '九年级', '高一', '高二', '高三']
SUBJECTS = ['语文', '数学', '英语', '物理', '化学', '生物', '道法', '历史', '地理',
            '科学', '信息技术', '综合']
STAGES = ['小学', '初中', '高中']

CATEGORIES = ['单元测试', '同步练', '专项突破', '模拟卷', '统考真题', '校考真题',
              '竞赛·选拔卷', '讲义', '教辅整书', '课件与音视频', '专题训练', '其他']

GRADE_STAGE = {'一年级': '小学', '二年级': '小学', '三年级': '小学', '四年级': '小学',
               '五年级': '小学', '六年级': '小学', '七年级': '初中', '八年级': '初中',
               '九年级': '初中', '高一': '高中', '高二': '高中', '高三': '高中'}

# 有答案的试卷才适合自动批改
EXAM_CATEGORIES = {'单元测试', '同步练', '专项突破', '模拟卷', '统考真题', '校考真题', '专题训练',
                   '竞赛·选拔卷'}
# 老师邀请码：必须由环境变量 TEACHER_CODE 提供；未设置时不匹配任何邀请码，教师注册默认关闭。
# 上线环境请在启动环境里设置成不易猜的值；前端注册页不展示明文。
TEACHER_CODE = os.environ.get('TEACHER_CODE')

# 培训收费：每次课（2 小时）单价，按学段
PRICES = {'小学': 300.0, '初中': 400.0, '高中': 800.0}
CALC_DIR = os.path.join(TEACH_ROOT, '计算训练')


def get_secret():
    if os.path.exists(SECRET_FILE):
        with open(SECRET_FILE, 'r', encoding='utf-8') as f:
            return f.read().strip()
    import secrets
    s = secrets.token_hex(32)
    with open(SECRET_FILE, 'w', encoding='utf-8') as f:
        f.write(s)
    return s
