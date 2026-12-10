// Nano Banana 3 专题页：官方演示视频的懒加载、自动播放，以及首屏视频的暂停按钮。
// 视频没有 src，只有 data-src：滚到视口附近（提前 500px）才设置 src；进入视口才播放，离开就暂停。
// 以下情况只显示封面图，不自动播放：用户开了「减少动效」，或浏览器开了「省流量」（Save-Data）。
// 首屏三个视频共用一个暂停按钮（WCAG 2.2.2：自动播放超过 5 秒的动画必须能暂停）；用户暂停后，滚动不会再让它们自己播放。
(function () {
  var vids = [].slice.call(document.querySelectorAll('video.nb-demo[data-src]'));
  if (!vids.length) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var conn = navigator.connection || {};
  var still = reduce || conn.saveData === true;           // 不自动播放
  var hero = vids.filter(function (v) { return v.classList.contains('nb-hero-vid'); });
  var toggle = document.querySelector('.nb-hero-toggle');
  var heroPaused = still;                                  // 首屏视频当前是否处于「暂停」状态
  var hasIO = 'IntersectionObserver' in window;

  function load(v) {
    var src = v.getAttribute('data-src');
    if (src) { v.src = src; v.removeAttribute('data-src'); v.preload = 'auto'; }
  }
  function play(v) {
    load(v);
    var p = v.play();
    if (p && p.catch) p.catch(function () {});
  }
  function setToggle(paused) {
    heroPaused = paused;
    if (!toggle) return;
    toggle.setAttribute('data-state', paused ? 'paused' : 'playing');
    var label = toggle.getAttribute(paused ? 'data-label-play' : 'data-label-pause');
    if (label) toggle.setAttribute('aria-label', label);
  }

  if (toggle) {
    setToggle(heroPaused);
    toggle.addEventListener('click', function () {
      var next = !heroPaused;
      setToggle(next);
      hero.forEach(function (v) { if (next) v.pause(); else play(v); });
    });
  } else if (hero.length) {
    // 没有按钮时（理论上不会发生）：保持自动播放，不能让用户无法停止
    heroPaused = still;
  }

  if (still) {
    // 非首屏的演示视频给原生控件，让用户自己点
    vids.forEach(function (v) { if (hero.indexOf(v) < 0) v.controls = true; });
  }
  if (!hasIO) {
    if (!still) hero.forEach(play);
    return;
  }

  var near = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { load(e.target); near.unobserve(e.target); } });
  }, { rootMargin: '500px 0px' });
  vids.forEach(function (v) { near.observe(v); });
  if (still) return;

  var seen = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      var v = e.target, isHero = hero.indexOf(v) >= 0;
      if (e.isIntersecting) {
        if (!(isHero && heroPaused)) play(v);
      } else {
        v.pause();
      }
    });
  }, { threshold: 0.35 });
  vids.forEach(function (v) { seen.observe(v); });
})();
