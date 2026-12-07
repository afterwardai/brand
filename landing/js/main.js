/**
 * Afterward AI — Main Landing Page Controller
 */
(function (global) {
  'use strict';

  function showToast(message) {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = 'toast-item';
    toast.innerHTML =
      '<span style="width: 7px; height: 7px; border-radius: 0; background-color: var(--accent-cyan); flex-shrink: 0;" aria-hidden="true"></span><span></span>';
    toast.querySelector('span:last-child').textContent = message;
    container.appendChild(toast);

    requestAnimationFrame(function () {
      toast.classList.add('is-visible');
    });

    setTimeout(function () {
      toast.classList.remove('is-visible');
      setTimeout(function () {
        toast.remove();
      }, 220);
    }, 2800);
  }

  function copyText(text, prefix, label) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard
        .writeText(text)
        .then(function () {
          showToast(prefix + (label || text));
        })
        .catch(function () {
          fallbackCopy(text, prefix, label);
        });
      return;
    }
    fallbackCopy(text, prefix, label);
  }

  function fallbackCopy(text, prefix, label) {
    const el = document.createElement('textarea');
    el.value = text;
    el.style.position = 'fixed';
    el.style.opacity = '0';
    document.body.appendChild(el);
    el.select();
    try {
      document.execCommand('copy');
      showToast(prefix + (label || text));
    } catch (_err) {
      showToast(text);
    }
    document.body.removeChild(el);
  }

  function bindGlobalActions() {
    document.querySelectorAll('[data-banner-mode]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        const mode = btn.getAttribute('data-banner-mode');
        if (global.AfterwardBanner) {
          global.AfterwardBanner.setMode(mode);
        }
      });
    });

    ['hero-copy-brew', 'download-copy-brew'].forEach(function (id) {
      const el = document.getElementById(id);
      if (el) {
        el.addEventListener('click', function () {
          copyText('brew install --cask afterward', 'Copied: ');
        });
      }
    });

    const forkhandBtn = document.getElementById('factory-copy-btn');
    if (forkhandBtn) {
      forkhandBtn.addEventListener('click', function () {
        copyText('aw factory dispatch --spec ./spec.md', 'Copied: ');
      });
    }

    const dmgBtn = document.getElementById('download-dmg-btn');
    if (dmgBtn) {
      dmgBtn.addEventListener('click', function () {
        showToast('Preparing Afterward-2.4.0-arm64.dmg (Apple Silicon)…');
      });
    }
  }

  function bindAgentPlate() {
    const plate = document.querySelector('[data-agent-plate]');
    if (!plate) return;

    const tabs = Array.prototype.slice.call(plate.querySelectorAll('[data-agent-tab]'));
    const panels = Array.prototype.slice.call(plate.querySelectorAll('[data-agent-panel]'));

    function select(tab, focus) {
      const key = tab.getAttribute('data-agent-tab');
      tabs.forEach(function (t) {
        const on = t === tab;
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
      });
      panels.forEach(function (p) {
        p.hidden = p.getAttribute('data-agent-panel') !== key;
      });
      if (focus) tab.focus();
    }

    tabs.forEach(function (tab, i) {
      tab.addEventListener('click', function () { select(tab, false); });
      tab.addEventListener('keydown', function (e) {
        let next = -1;
        if (e.key === 'ArrowRight') next = (i + 1) % tabs.length;
        else if (e.key === 'ArrowLeft') next = (i - 1 + tabs.length) % tabs.length;
        else if (e.key === 'Home') next = 0;
        else if (e.key === 'End') next = tabs.length - 1;
        if (next > -1) {
          e.preventDefault();
          select(tabs[next], true);
        }
      });
    });

    const copyBtn = plate.querySelector('[data-agent-copy]');
    if (copyBtn) {
      copyBtn.addEventListener('click', function () {
        const visible = panels.filter(function (p) { return !p.hidden; })[0];
        if (!visible) return;
        copyText(visible.textContent.trim(), 'Copied prompt for ', visible.getAttribute('data-agent-panel') === 'claude' ? 'Claude Code' : visible.getAttribute('data-agent-panel') === 'codex' ? 'Codex' : 'Cursor');
      });
    }
  }

  // Keyboard shortcuts advertised by the keycaps: D = download, B = copy brew command.
  function bindShortcuts() {
    document.addEventListener('keydown', function (e) {
      if (e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return;
      const t = e.target;
      if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
      const key = e.key.toLowerCase();
      if (key === 'd') {
        const target = document.getElementById('download');
        if (target) {
          target.scrollIntoView();
          history.replaceState(null, '', '#download');
        }
      } else if (key === 'b') {
        copyText('brew install --cask afterward', 'Copied: ');
      }
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    bindGlobalActions();
    bindAgentPlate();
    bindShortcuts();
    if (global.AfterwardBanner) {
      global.AfterwardBanner.init();
    }
    if (global.AfterwardDemos) {
      global.AfterwardDemos.init();
    }
  });

  global.AfterwardUI = {
    showToast: showToast
  };
})(window);
