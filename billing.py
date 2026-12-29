# -*- coding: utf-8 -*-
"""培训计划与费用结算"""
import datetime
import db
import config


def now_str():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def price_of(stage):
    return float(config.PRICES.get(stage or '', 0))


def create_plan(student_id, title, stage, grade, subject, total_lessons, price=None, start_date='', note=''):
    price = price_of(stage) if price in (None, '') else float(price)
    return db.execute(
        'INSERT INTO plans(student_id,title,stage,grade,subject,total_lessons,price,start_date,status,note,created_at)'
        ' VALUES(?,?,?,?,?,?,?,?,?,?,?)',
        (student_id, title, stage, grade, subject, float(total_lessons or 0), price,
         start_date or datetime.date.today().strftime('%Y-%m-%d'), 'active', note, now_str()))


def add_record(plan_id, kind, date='', hours=0.0, amount=0.0, note=''):
    p = db.q1('SELECT * FROM plans WHERE id=?', (plan_id,))
    if not p:
        return None
    if kind == 'lesson':
        amount = round(float(hours or 0) * float(p['price'] or 0), 2)
    return db.execute(
        'INSERT INTO plan_records(plan_id,student_id,kind,date,hours,amount,note,created_at) VALUES(?,?,?,?,?,?,?,?)',
        (plan_id, p['student_id'], kind, date or datetime.date.today().strftime('%Y-%m-%d'),
         float(hours or 0), float(amount or 0), note or '', now_str()))


def plan_totals(plan):
    """返回 dict: 已上课时、已应收、已收、欠费、剩余课时"""
    rows = db.qall('SELECT kind,SUM(hours) h,SUM(amount) a FROM plan_records WHERE plan_id=? GROUP BY kind', (plan['id'],))
    h = {r['kind']: (r['h'] or 0) for r in rows}
    a = {r['kind']: (r['a'] or 0) for r in rows}
    done = round(h.get('lesson', 0), 2)
    due = round(a.get('lesson', 0) + a.get('adjust', 0), 2)
    paid = round(a.get('payment', 0) - a.get('refund', 0), 2)
    left = round(float(plan['total_lessons'] or 0) - done, 2)
    return {'done': done, 'due': due, 'paid': paid, 'owe': round(due - paid, 2), 'left': left}


def plan_list():
    plans = db.qall("""SELECT p.*, u.name uname, u.username FROM plans p JOIN users u ON p.student_id=u.id
                       ORDER BY p.status='closed', p.id DESC""")
    for p in plans:
        p.update(plan_totals(p))
    total_due = round(sum(p['due'] for p in plans), 2)
    total_paid = round(sum(p['paid'] for p in plans), 2)
    total_owe = round(sum(p['owe'] for p in plans), 2)
    return plans, {'due': total_due, 'paid': total_paid, 'owe': total_owe}


def student_plans(student_id):
    plans = db.qall('SELECT * FROM plans WHERE student_id=? ORDER BY status=\'closed\', id DESC', (student_id,))
    for p in plans:
        p.update(plan_totals(p))
        p['records'] = db.qall('SELECT * FROM plan_records WHERE plan_id=? ORDER BY date DESC, id DESC', (p['id'],))
    return plans


# ---------------- 每周排课（日历） ----------------
WEEK_NAMES = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']


def monday_of(d=None):
    """任意日期所在周的周一"""
    if d is None:
        d = datetime.date.today()
    elif isinstance(d, str):
        try:
            d = datetime.date.fromisoformat(d[:10])
        except ValueError:
            d = datetime.date.today()
    return d - datetime.timedelta(days=d.weekday())


def add_schedule(plan_id, weekday, start_time, hours=2.0, start_week='', note=''):
    p = db.q1('SELECT * FROM plans WHERE id=?', (plan_id,))
    if not p:
        return None
    sw = monday_of(start_week or None).isoformat()
    # 同一学员同一时间重复排课就不再插
    dup = db.q1("""SELECT id FROM schedules WHERE plan_id=? AND weekday=? AND start_time=? AND active=1""",
                (plan_id, int(weekday), start_time))
    if dup:
        return dup['id']
    return db.execute(
        'INSERT INTO schedules(plan_id,student_id,weekday,start_time,hours,start_week,active,note,created_at)'
        ' VALUES(?,?,?,?,?,?,1,?,?)',
        (plan_id, p['student_id'], int(weekday), start_time, float(hours or 2), sw, note or '', now_str()))


def del_schedule(sid):
    db.execute('DELETE FROM schedules WHERE id=?', (sid,))


def plan_schedules(plan_id):
    return db.qall("""SELECT * FROM schedules WHERE plan_id=? AND active=1
                      ORDER BY weekday, start_time""", (plan_id,))


def week_schedule(week_start=None):
    """某一周的排课：返回 (周一日期, 7 天列表)；每天含 date/name/slots"""
    mon = monday_of(week_start)
    sun = mon + datetime.timedelta(days=6)
    rows = db.qall("""SELECT s.*, p.title, p.subject, p.stage, p.price, u.name uname
                      FROM schedules s JOIN plans p ON s.plan_id=p.id JOIN users u ON s.student_id=u.id
                      WHERE s.active=1 AND p.status='active'
                        AND (s.start_week IS NULL OR s.start_week='' OR s.start_week<=?)
                      ORDER BY s.start_time, u.name""", (sun.isoformat(),))
    done = {}
    for r in db.qall("""SELECT plan_id, date FROM plan_records WHERE kind='lesson' AND date>=? AND date<=?""",
                     (mon.isoformat(), sun.isoformat())):
        done[(r['plan_id'], r['date'])] = True
    days = []
    for wd in range(1, 8):
        date = mon + datetime.timedelta(days=wd - 1)
        slots = []
        for s in rows:
            if int(s['weekday']) != wd:
                continue
            s = dict(s)
            s['date'] = date.isoformat()
            s['done'] = done.get((s['plan_id'], s['date']), False)
            slots.append(s)
        slots.sort(key=lambda x: x['start_time'])
        days.append({'weekday': wd, 'name': WEEK_NAMES[wd - 1], 'date': date.isoformat(),
                     'md': '%d/%d' % (date.month, date.day), 'today': date == datetime.date.today(),
                     'slots': slots})
    return mon, days
