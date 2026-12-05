// 迁移指南页：代码块复制按钮。按钮用 aria-controls 指向 <pre id>，复制成功后短暂显示 data-done 文案。
(function () {
  document.documentElement.classList.remove('no-js');
  var buttons = document.querySelectorAll('.sw-copy');
  buttons.forEach(function (btn) {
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
        try { document.execCommand('copy'); finish(); } catch (e) {}
        document.body.removeChild(ta);
      }
    });
  });
})();
