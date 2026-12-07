// 视频能力页：官方示例视频直接引用厂商地址，滚动到视口附近才设置 src（页面上有十几个视频，不能一打开就同时请求）。
// 没有 JS 或不支持 IntersectionObserver 时，一次性全部加载元数据；figcaption 里始终有指向官方来源页面的链接。
(function () {
  var vids = document.querySelectorAll('video[data-src]');
  function load(v) {
    if (!v.getAttribute('data-src')) return;
    v.src = v.getAttribute('data-src');
    v.preload = 'metadata';
    v.removeAttribute('data-src');
  }
  if (!('IntersectionObserver' in window)) {
    vids.forEach(load);
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { load(e.target); io.unobserve(e.target); }
    });
  }, { rootMargin: '400px 0px' });
  vids.forEach(function (v) { io.observe(v); });
})();

// 首屏视频墙：静音循环预览，进入视口才加载；用户开了「减少动效」就只显示封面不自动播放。
(function () {
  var autos = document.querySelectorAll('video[data-auto]');
  if (!autos.length) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || !('IntersectionObserver' in window)) return;
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      var v = e.target;
      if (e.isIntersecting) {
        if (v.getAttribute('data-src')) { v.src = v.getAttribute('data-src'); v.removeAttribute('data-src'); v.preload = 'auto'; }
        var p = v.play(); if (p && p.catch) p.catch(function () {});
      } else { v.pause(); }
    });
  }, { threshold: 0.25 });
  autos.forEach(function (v) { io.observe(v); });
})();

// 效果速览：按厂商筛选。
(function () {
  var tabs = document.querySelectorAll('.vh-ft');
  var cards = document.querySelectorAll('.vh-gal .vh-clip');
  tabs.forEach(function (t) {
    t.addEventListener('click', function () {
      var f = t.getAttribute('data-f');
      tabs.forEach(function (x) { x.classList.toggle('on', x === t); });
      cards.forEach(function (c) {
        var show = f === 'all' || c.getAttribute('data-fam') === f;
        c.hidden = !show;
        if (!show) { var v = c.querySelector('video'); if (v) v.pause(); }
      });
    });
  });
})();

// retry-once：官方外链视频偶尔因网络拥塞加载失败，失败后等 1.5 秒重新请求一次；仍失败就保留封面和「官方来源页面」链接。
(function () {
  document.querySelectorAll('video').forEach(function (v) {
    var tried = false;
    v.addEventListener('error', function () {
      if (tried || !v.currentSrc) return;
      tried = true;
      setTimeout(function () { v.load(); }, 1500);
    });
  });
})();
