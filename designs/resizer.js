/* Wraps each responsive mock (.mock-wrap > .gl-win | .fs-win) in a frame you can drag to any width.
   Handles on both edges, size presets, a live width readout, and arrow keys on a focused handle.
   The mock itself answers with container queries, so nothing here knows about breakpoints except the readout label. */
(function () {
  'use strict';
  var MIN = 320, MAX = 2560;
  var PRESETS = [['Phone', 390], ['Tablet', 768], ['Laptop', 1024], ['Desktop', 1440], ['Large', 1920], ['Ultra', 2560], ['Fit', null]];
  function label(w) { return w >= 880 ? 'Wide' : w >= 720 ? 'Icon rail' : w >= 560 ? 'Stacked' : 'Phone layout'; }

  document.querySelectorAll('.mock-wrap').forEach(function (wrap) {
    var mock = wrap.querySelector('.gl-win, .fs-win');
    if (!mock) return;
    var frame = document.createElement('div');
    frame.className = 'rz';
    var outer = document.createElement('div');
    outer.className = 'rz-o';
    mock.parentNode.insertBefore(outer, mock);
    outer.appendChild(frame);
    frame.appendChild(mock);

    var bar = document.createElement('div');
    bar.className = 'rz-bar';
    bar.innerHTML = '<span>Preview width</span>';
    var read = document.createElement('span');
    read.className = 'rz-read';
    var btns = PRESETS.map(function (p) {
      var b = document.createElement('button');
      b.type = 'button'; b.textContent = p[0]; b.setAttribute('aria-pressed', 'false');
      b.addEventListener('click', function () { set(p[1]); });
      bar.appendChild(b);
      return b;
    });
    bar.appendChild(read);
    wrap.parentNode.insertBefore(bar, wrap);

    function avail() {
      var cs = getComputedStyle(wrap);
      var inner = wrap.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      return Math.max(MIN, inner);
    }
    var current = null; // null = fit the column
    function maxVis() { return Math.max(avail(), window.innerWidth - 72); }
    function zoomFor(w) { var m = maxVis(); return w > m ? m / w : 1; }
    function set(w) {
      var a = avail();
      current = w == null ? null : Math.max(MIN, Math.min(w, MAX));
      if (current != null && Math.abs(current - a) <= 1) current = null;
      var tw = current == null ? a : current, z = zoomFor(tw), vis = tw * z;
      frame.style.setProperty('--rz-w', z < 1 || current != null ? tw + 'px' : '100%');
      frame.style.transform = z < 1 ? 'scale(' + z + ')' : '';
      var ml = '';
      if (vis > a + 1) { // break out of the column, centred in the window
        var left = wrap.getBoundingClientRect().left + parseFloat(getComputedStyle(wrap).paddingLeft);
        ml = ((window.innerWidth - vis) / 2 - left) + 'px';
      }
      outer.style.width = current == null ? '100%' : vis + 'px';
      outer.style.marginLeft = ml; outer.style.marginRight = ml ? '0' : '';
      fit();
      sync();
    }
    function fit() {
      var z = zoomFor(current == null ? avail() : current);
      outer.style.height = z < 1 ? Math.round(frame.offsetHeight * z) + 'px' : '';
    }
    function sync() {
      var a = avail(), tw = current == null ? Math.round(a) : Math.round(current), z = zoomFor(tw);
      read.innerHTML = tw + ' px<em>' + label(tw) + (z < 1 ? ' · scaled to ' + Math.round(z * 100) + '%' : '') + '</em>';
      btns.forEach(function (b, i) {
        var p = PRESETS[i];
        b.setAttribute('aria-pressed', String(p[1] == null ? current == null : current === p[1]));
      });
    }

    ['l', 'r'].forEach(function (side) {
      var h = document.createElement('button');
      h.type = 'button'; h.className = 'rz-h ' + side;
      h.setAttribute('role', 'separator'); h.setAttribute('aria-orientation', 'vertical');
      h.setAttribute('aria-label', 'Drag to resize the preview. Arrow keys also work.');
      frame.appendChild(h);
      var startX = 0, startW = 0, dir = side === 'r' ? 1 : -1;
      h.addEventListener('pointerdown', function (e) {
        e.preventDefault();
        startX = e.clientX; startW = current == null ? avail() : current;
        frame.classList.add('is-drag');
        h.setPointerCapture(e.pointerId);
      });
      h.addEventListener('pointermove', function (e) {
        if (!frame.classList.contains('is-drag')) return;
        set(startW + dir * (e.clientX - startX) * 2 / zoomFor(startW)); // frame is centred, so each edge moves half the change
      });
      function end(e) { frame.classList.remove('is-drag'); try { h.releasePointerCapture(e.pointerId); } catch (_) {} sync(); }
      h.addEventListener('pointerup', end); h.addEventListener('pointercancel', end);
      h.addEventListener('keydown', function (e) {
        var step = e.shiftKey ? 64 : 16, w = current == null ? avail() : current;
        if (e.key === 'ArrowRight') { set(w + dir * step * 2); e.preventDefault(); }
        else if (e.key === 'ArrowLeft') { set(w - dir * step * 2); e.preventDefault(); }
        else if (e.key === 'Home') { set(MIN); e.preventDefault(); }
        else if (e.key === 'PageUp') { set(MAX); e.preventDefault(); }
        else if (e.key === 'End') { set(null); e.preventDefault(); }
      });
    });
    window.addEventListener('resize', function () { if (current != null) set(current); else sync(); });
    if (window.ResizeObserver) new ResizeObserver(function () { fit(); sync(); }).observe(frame);
    set(null);
  });
})();
