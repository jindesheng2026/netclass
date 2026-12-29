(function () {
  const examId = window.EXAM_ID;
  const cards = Array.from(document.querySelectorAll('.q-card'));
  const side = document.getElementById('side');
  const stateEl = document.getElementById('saveState');
  const timerEl = document.getElementById('timer');
  let left = parseInt(timerEl.dataset.left || '0', 10);
  let submitting = false;

  function collect() {
    const out = {};
    cards.forEach(function (card) {
      const qid = card.dataset.qid;
      const kind = card.querySelector('input.ans, textarea.solve, input[type=radio], input[type=checkbox]');
      if (!kind) return;
      if (kind.type === 'radio') {
        const checked = card.querySelector('input[type=radio]:checked');
        out[qid] = checked ? checked.value : '';
      } else if (kind.type === 'checkbox') {
        const checked = Array.from(card.querySelectorAll('input[type=checkbox]:checked')).map(function (c) { return c.value; });
        out[qid] = checked.join(',');
      } else {
        out[qid] = kind.value;
      }
    });
    return out;
  }

  function refreshSide() {
    const answers = collect();
    side.querySelectorAll('a').forEach(function (a) {
      const v = answers[a.dataset.qid];
      a.classList.toggle('done', v !== undefined && String(v).trim() !== '');
    });
  }

  async function save(silent) {
    if (submitting) return;
    try {
      const r = await fetch('/api/exam/' + examId + '/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ answers: collect() })
      });
      const d = await r.json();
      if (d.ok) {
        stateEl.textContent = '已保存 ' + new Date().toLocaleTimeString().slice(0, 5);
      } else {
        stateEl.textContent = '保存失败';
      }
    } catch (e) {
      stateEl.textContent = '网络异常，稍后重试';
    }
    refreshSide();
  }

  document.querySelectorAll('.opt').forEach(function (opt) {
    opt.addEventListener('click', function (e) {
      e.preventDefault();   /* 原生激活交给下面的 change 处理，避免鼠标路径重复保存 */
      const card = opt.closest('.q-card');
      const inputs = card.querySelectorAll('input');
      const input = opt.querySelector('input');
      if (!input) return;
      if (input.type === 'radio') {
        inputs.forEach(function (i) { i.checked = false; });
        input.checked = true;
        card.querySelectorAll('.opt').forEach(function (o) { o.classList.remove('sel'); });
        opt.classList.add('sel');
      } else {
        input.checked = !input.checked;
        opt.classList.toggle('sel', input.checked);
      }
      save(true);
    });
  });

  /* 键盘路径：视觉隐藏的原生 radio/checkbox 仍可 Tab 聚焦，空格/方向键触发 change */
  document.querySelectorAll('.opt input').forEach(function (input) {
    input.addEventListener('change', function () {
      const opt = input.closest('.opt');
      const card = opt && opt.closest('.q-card');
      if (!card) return;
      if (input.type === 'radio') {
        card.querySelectorAll('.opt').forEach(function (o) { o.classList.remove('sel'); });
        card.querySelectorAll('input[type=radio]').forEach(function (i) {
          if (i !== input) i.checked = false;
        });
        opt.classList.add('sel');
      } else {
        opt.classList.toggle('sel', input.checked);
      }
      save(true);
    });
  });

  document.querySelectorAll('input.ans, textarea.solve').forEach(function (el) {
    el.addEventListener('change', function () { save(true); });
  });

  function showTime() {
    const m = String(Math.floor(left / 60)).padStart(2, '0');
    const s = String(left % 60).padStart(2, '0');
    timerEl.textContent = m + ':' + s;
  }
  function tick() {
    left = Math.max(0, left - 1);
    showTime();
    if (left <= 0) {
      if (!submitting) { submit(true); }
      return;
    }
    if (left <= 300) timerEl.classList.add('low');
  }
  if (timerEl.dataset.left !== undefined && parseInt(timerEl.dataset.left, 10) > 0) {
    showTime();
    setInterval(tick, 1000);
  }

  setInterval(function () { save(true); }, 30000);

  async function submit(auto) {
    if (submitting) return;
    if (!auto) {
      const answers = collect();
      const blank = Object.values(answers).filter(function (v) { return String(v).trim() === ''; }).length;
      if (blank > 0 && !confirm('还有 ' + blank + ' 题没作答，确定交卷吗？')) return;
    }
    submitting = true;
    const btns = [document.getElementById('submitBtn'), document.getElementById('submitBtn2')];
    btns.forEach(function (b) { if (b) { b.disabled = true; b.textContent = '批改中…'; } });
    try {
      const r = await fetch('/exam/' + examId + '/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ answers: collect() })
      });
      if (r.redirected || r.ok) {
        window.location.href = '/result/' + examId;
      } else {
        throw new Error('提交失败');
      }
    } catch (e) {
      submitting = false;
      btns.forEach(function (b) { if (b) { b.disabled = false; b.textContent = '交卷'; } });
      alert('提交失败，请检查服务是否在运行，然后重试。');
    }
  }

  var btn1 = document.getElementById('submitBtn');
  var btn2 = document.getElementById('submitBtn2');
  if (btn1) btn1.addEventListener('click', function () { submit(false); });
  if (btn2) btn2.addEventListener('click', function () { submit(false); });

  window.addEventListener('scroll', function () {
    let cur = null;
    cards.forEach(function (c) {
      const top = c.getBoundingClientRect().top;
      if (top < 160) cur = c.dataset.qid;
    });
    side.querySelectorAll('a').forEach(function (a) {
      a.classList.toggle('cur', a.dataset.qid === cur);
    });
  });

  refreshSide();
})();
