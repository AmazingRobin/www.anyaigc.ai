// 企业接入页：顶栏滚动状态、移动端抽屉、模型矩阵和企业场景标签页、代码复制按钮。没有 JS 时模型矩阵四个分类全部展开。
(function () {
  var root = document.documentElement;
  root.classList.remove('no-js');

  var nav = document.getElementById('nav');
  function onScroll() { if (nav) nav.classList.toggle('scrolled', window.scrollY > 8); }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  var drawer = document.getElementById('drawer');
  var mask = document.getElementById('mask');
  var ham = document.getElementById('ham');
  function setDrawer(on) {
    if (!drawer) return;
    drawer.classList.toggle('on', on);
    mask.classList.toggle('on', on);
    ham.setAttribute('aria-expanded', on ? 'true' : 'false');
  }
  if (ham) ham.addEventListener('click', function () { setDrawer(!drawer.classList.contains('on')); });
  if (mask) mask.addEventListener('click', function () { setDrawer(false); });
  document.querySelectorAll('[data-close-drawer]').forEach(function (el) {
    el.addEventListener('click', function () { setDrawer(false); });
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setDrawer(false); });

  var tabs = document.querySelectorAll('.mtab');
  var panes = document.querySelectorAll('.mpane');
  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      var id = tab.getAttribute('data-t');
      tabs.forEach(function (t) {
        var on = t === tab;
        t.classList.toggle('on', on);
        t.setAttribute('aria-selected', on ? 'true' : 'false');
      });
      panes.forEach(function (p) { p.classList.toggle('on', p.getAttribute('data-p') === id); });
    });
  });

  var stabs = document.querySelectorAll('.stab');
  var spanes = document.querySelectorAll('.spane');
  stabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      var id = tab.getAttribute('data-s');
      stabs.forEach(function (t) {
        var on = t === tab;
        t.classList.toggle('on', on);
        t.setAttribute('aria-selected', on ? 'true' : 'false');
      });
      spanes.forEach(function (p) { p.classList.toggle('on', p.getAttribute('data-sp') === id); });
    });
  });

  document.querySelectorAll('.e-copy').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var pre = document.getElementById(btn.getAttribute('aria-controls'));
      if (!pre) return;
      var text = pre.innerText;
      var done = btn.getAttribute('data-done') || 'Copied';
      var label = btn.textContent;
      var finish = function () {
        btn.textContent = done;
        setTimeout(function () { btn.textContent = label; }, 1600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(finish, function () {});
      } else {
        var ta = document.createElement('textarea');
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand('copy'); finish(); } catch (err) {}
        document.body.removeChild(ta);
      }
    });
  });
})();
