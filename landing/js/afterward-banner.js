/**
 * Afterward AI — Signal-to-Calm Hero Banner
 * Visualizes turbulent autonomous agent bursts passing through Afterward's
 * 22.5-degree Catalyst mark into legible traces, verified PRs, and reclaimed disk.
 */
(function (global) {
  'use strict';

  const prefersReducedMotion =
    typeof window !== 'undefined' &&
    window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const modes = {
    storm: {
      dotClass: 'status-pulse--storm',
      status: 'Afterward Engine · High-concurrency burst active',
      rate: '118 events/s',
      spans: '19 active',
      disk: '140.77 GB',
      title: 'When agents sprint, raw output piles up fast',
      desc:
        'Concurrent worktrees, retried tool calls, and orphaned build targets multiply within minutes, before a human can read a single diff.',
      turbulence: 1.8,
      speed: 2.3,
      feed: [
        { label: '3 parallel worktrees writing diffs', chip: 'BURST', chipClass: 'chip-amber' },
        { label: 'cargo & next.js caches growing', chip: '+18.4 GB', chipClass: 'chip-indigo' },
        { label: '47 tool spans queued for indexing', chip: 'LIVE', chipClass: 'chip-cyan' }
      ]
    },
    distill: {
      dotClass: 'status-pulse--distill',
      status: 'Afterward Engine · Distilling agent wake',
      rate: '42 events/s',
      spans: '7 verified',
      disk: '129.95 GB',
      title: 'Turning raw agent bursts into legible state',
      desc:
        'As agents spawn worktrees, retry tools, and write caches, Afterward strips idle noise, maps every LLM span, and classifies leftover gigabytes by regret.',
      turbulence: 0.9,
      speed: 1.15,
      feed: [
        { label: 'Idle away-time stripped from trace', chip: '-42m gap', chipClass: 'chip-cyan' },
        { label: 'PR #418 verified · 18/18 tests passed', chip: 'READY', chipClass: 'chip-emerald' },
        { label: 'Rebuildable caches isolated safely', chip: '80.33 GB', chipClass: 'chip-indigo' }
      ]
    },
    calm: {
      dotClass: 'status-pulse--calm',
      status: 'Afterward Engine · Calm verified',
      rate: '0 churn/s',
      spans: '3 clean spans',
      disk: '0.00 GB left',
      title: 'Clear traces, snapshot safety, zero clutter',
      desc:
        'You review concise working-time waterfalls, merge tested pull requests, and reclaim gigabytes with a local snapshot protecting uncommitted work.',
      turbulence: 0.18,
      speed: 0.55,
      feed: [
        { label: 'Local snapshot armed before cleanup', chip: 'GUARDED', chipClass: 'chip-emerald' },
        { label: 'Working-time trace saved to SQLite', chip: '2m 48s', chipClass: 'chip-cyan' },
        { label: '129.95 GB returned to Macintosh HD', chip: 'CLEAN', chipClass: 'chip-emerald' }
      ]
    }
  };

  let currentModeKey = 'distill';
  let currentTurbulence = modes.distill.turbulence;
  let currentSpeed = modes.distill.speed;
  let canvas, ctx;
  let width = 640;
  let height = 340;
  let dpr = 1;
  let particles = [];
  let animTime = 0;

  function createParticles() {
    const count = 48;
    particles = [];
    for (let i = 0; i < count; i++) {
      particles.push({
        progress: Math.random(),
        lane: (Math.random() - 0.5) * 2,
        targetRow: (i % 5) - 2,
        speedOffset: 0.75 + Math.random() * 0.5,
        phase: Math.random() * Math.PI * 2,
        radius: 1.6 + Math.random() * 1.6,
        hueKind: i % 3
      });
    }
  }

  function resizeCanvas() {
    if (!canvas || !ctx) return;
    const parent = canvas.parentElement;
    if (!parent) return;
    width = parent.clientWidth || 640;
    height = parent.clientHeight || 340;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function drawAfterwardPrism(cx, cy, scale) {
    ctx.save();
    ctx.translate(cx - 32 * scale, cy - 32 * scale);
    ctx.scale(scale, scale);

    // Subtle prism field glow
    const rad = ctx.createRadialGradient(34, 34, 4, 34, 34, 44);
    rad.addColorStop(0, 'rgba(6, 182, 212, 0.22)');
    rad.addColorStop(0.55, 'rgba(79, 70, 229, 0.14)');
    rad.addColorStop(1, 'rgba(9, 9, 11, 0)');
    ctx.fillStyle = rad;
    ctx.beginPath();
    ctx.arc(34, 34, 44, 0, Math.PI * 2);
    ctx.fill();

    // Echo Vector (M12 50L27 14H34L19 50H12Z)
    ctx.fillStyle = 'rgba(6, 182, 212, 0.42)';
    ctx.beginPath();
    ctx.moveTo(12, 50);
    ctx.lineTo(27, 14);
    ctx.lineTo(34, 14);
    ctx.lineTo(19, 50);
    ctx.closePath();
    ctx.fill();

    // Forward-Leaning Ribbon (M23 50L38 14H46L56 50H47.5L41.5 26.5L31.5 50H23Z)
    const ribGrad = ctx.createLinearGradient(23, 14, 56, 50);
    ribGrad.addColorStop(0, '#FAFAFA');
    ribGrad.addColorStop(1, '#E4E4E7');
    ctx.fillStyle = ribGrad;
    ctx.beginPath();
    ctx.moveTo(23, 50);
    ctx.lineTo(38, 14);
    ctx.lineTo(46, 14);
    ctx.lineTo(56, 50);
    ctx.lineTo(47.5, 50);
    ctx.lineTo(41.5, 26.5);
    ctx.lineTo(31.5, 50);
    ctx.closePath();
    ctx.fill();

    // Catalyst Node (cx=43.5, cy=43.5, r=4)
    ctx.fillStyle = '#06B6D4';
    ctx.beginPath();
    ctx.arc(43.5, 43.5, 4, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  function renderFrame() {
    if (!ctx) return;

    const target = modes[currentModeKey];
    currentTurbulence += (target.turbulence - currentTurbulence) * 0.06;
    currentSpeed += (target.speed - currentSpeed) * 0.06;

    ctx.clearRect(0, 0, width, height);

    const midX = width * 0.5;
    const midY = height * 0.5;

    // Draw guide tracks on the left (storm) and right (clarity)
    for (let r = -2; r <= 2; r++) {
      const targetY = midY + r * 26;

      // Left turbulent guide line
      ctx.beginPath();
      ctx.strokeStyle = 'rgba(129, 140, 248, 0.16)';
      ctx.lineWidth = 1;
      for (let x = 16; x <= midX - 24; x += 12) {
        const norm = (midX - x) / (midX - 16);
        const wave =
          Math.sin(x * 0.035 - animTime * 2.2 + r * 1.4) * 22 * norm * currentTurbulence;
        const y = midY + r * 26 * (0.4 + norm * 0.7) + wave;
        if (x === 16) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();

      // Right laminar clarity track
      ctx.beginPath();
      ctx.strokeStyle =
        r === 0 ? 'rgba(6, 182, 212, 0.42)' : 'rgba(16, 185, 129, 0.24)';
      ctx.lineWidth = r === 0 ? 1.5 : 1;
      ctx.moveTo(midX + 28, targetY);
      ctx.lineTo(width - 16, targetY);
      ctx.stroke();
    }

    // Center vertical filter hairline
    ctx.beginPath();
    ctx.strokeStyle = 'rgba(6, 182, 212, 0.22)';
    ctx.setLineDash([4, 5]);
    ctx.moveTo(midX, 38);
    ctx.lineTo(midX, height - 44);
    ctx.stroke();
    ctx.setLineDash([]);

    // Particles flowing from left storm through center prism into right laminar lanes
    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      if (!prefersReducedMotion) {
        p.progress += 0.0038 * currentSpeed * p.speedOffset;
        if (p.progress > 1) p.progress = 0;
      }

      const x = 16 + p.progress * (width - 32);
      let y;
      let color;

      if (x < midX) {
        const norm = 1 - x / midX;
        const chaos =
          Math.sin(animTime * 2.8 + p.phase + x * 0.03) * 32 * currentTurbulence * norm;
        const convergeY = midY + p.targetRow * 26;
        const startY = midY + p.lane * (height * 0.28);
        y = startY * norm + convergeY * (1 - norm) + chaos;
        color =
          p.hueKind === 0
            ? 'rgba(245, 158, 11, 0.85)'
            : p.hueKind === 1
              ? 'rgba(129, 140, 248, 0.85)'
              : 'rgba(167, 139, 250, 0.8)';
      } else {
        const afterNorm = (x - midX) / (width - midX);
        const laneY = midY + p.targetRow * 26;
        y = midY + (laneY - midY) * Math.min(1, afterNorm * 3.5);
        color = p.targetRow === 0 ? 'rgba(6, 182, 212, 0.95)' : 'rgba(52, 211, 153, 0.85)';
      }

      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(x, y, p.radius, 0, Math.PI * 2);
      ctx.fill();
    }

    // Draw Afterward 22.5° Catalyst Mark in center
    const markScale = width < 460 ? 1.15 : 1.45;
    drawAfterwardPrism(midX, midY, markScale);
  }

  function loop() {
    animTime += 0.016;
    renderFrame();
    if (!prefersReducedMotion) {
      requestAnimationFrame(loop);
    }
  }

  function renderDigest(modeKey) {
    const data = modes[modeKey];
    if (!data) return;

    const dot = document.getElementById('banner-status-dot');
    const statusText = document.getElementById('banner-status-text');
    const rateEl = document.getElementById('banner-metric-rate');
    const spansEl = document.getElementById('banner-metric-spans');
    const diskEl = document.getElementById('banner-metric-disk');
    const titleEl = document.getElementById('banner-digest-title');
    const descEl = document.getElementById('banner-digest-desc');
    const feedEl = document.getElementById('banner-digest-feed');

    if (dot) dot.className = 'status-pulse ' + data.dotClass;
    if (statusText) statusText.textContent = data.status;
    if (rateEl) rateEl.textContent = data.rate;
    if (spansEl) spansEl.textContent = data.spans;
    if (diskEl) diskEl.textContent = data.disk;
    if (titleEl) titleEl.textContent = data.title;
    if (descEl) descEl.textContent = data.desc;

    if (feedEl) {
      feedEl.innerHTML = data.feed
        .map(function (item) {
          return (
            '<div class="digest-row">' +
            '  <div class="digest-row-left">' +
            '    <span class="truncate" style="color: var(--text-main);">' +
            item.label +
            '</span>' +
            '  </div>' +
            '  <span class="digest-chip ' +
            item.chipClass +
            '">' +
            item.chip +
            '</span>' +
            '</div>'
          );
        })
        .join('');
    }
  }

  function setMode(modeKey) {
    if (!modes[modeKey]) return;
    currentModeKey = modeKey;

    document.querySelectorAll('[data-banner-mode]').forEach(function (btn) {
      const active = btn.getAttribute('data-banner-mode') === modeKey;
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
    });

    renderDigest(modeKey);
    if (prefersReducedMotion) {
      renderFrame();
    }
  }

  function init() {
    canvas = document.getElementById('afterward-canvas');
    if (canvas && canvas.getContext) {
      ctx = canvas.getContext('2d');
      createParticles();
      resizeCanvas();
      window.addEventListener('resize', function () {
        resizeCanvas();
        if (prefersReducedMotion) renderFrame();
      });
      loop();
    }
    setMode('distill');
  }

  global.AfterwardBanner = {
    init: init,
    setMode: setMode
  };
})(window);
