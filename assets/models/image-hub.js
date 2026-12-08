// 图片能力页：效果速览按厂商筛选。示例图都在仓库里，用原生 loading="lazy" 懒加载，不需要脚本。
(function () {
  var tabs = document.querySelectorAll('.vh-ft');
  var cards = document.querySelectorAll('.vh-gal .vh-clip');
  tabs.forEach(function (t) {
    t.addEventListener('click', function () {
      var f = t.getAttribute('data-f');
      tabs.forEach(function (x) { x.classList.toggle('on', x === t); });
      cards.forEach(function (c) {
        c.hidden = !(f === 'all' || c.getAttribute('data-fam') === f);
      });
    });
  });
})();

// 过程演示视频：进入视口附近才设置 src，进入视口再播放，离开就暂停；用户开了「减少动效」就只显示封面并给出播放控件。
(function () {
  var vids = document.querySelectorAll('.ih-demo video[data-src]');
  if (!vids.length) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function load(v) {
    if (v.getAttribute('data-src')) { v.src = v.getAttribute('data-src'); v.removeAttribute('data-src'); v.preload = 'metadata'; }
  }
  if (reduce || !('IntersectionObserver' in window)) {
    vids.forEach(function (v) { v.controls = true; });
    if (!('IntersectionObserver' in window)) return;
  }
  var near = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { load(e.target); near.unobserve(e.target); } });
  }, { rootMargin: '500px 0px' });
  vids.forEach(function (v) { near.observe(v); });
  if (reduce) return;
  var play = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      var v = e.target;
      if (e.isIntersecting) { load(v); var p = v.play(); if (p && p.catch) p.catch(function () {}); } else { v.pause(); }
    });
  }, { threshold: 0.35 });
  vids.forEach(function (v) { play.observe(v); });
})();
