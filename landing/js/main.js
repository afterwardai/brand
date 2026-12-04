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

  function copyText(text, prefix) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard
        .writeText(text)
        .then(function () {
          showToast(prefix + text);
        })
        .catch(function () {
          fallbackCopy(text, prefix);
        });
      return;
    }
    fallbackCopy(text, prefix);
  }

  function fallbackCopy(text, prefix) {
    const el = document.createElement('textarea');
    el.value = text;
    el.style.position = 'fixed';
    el.style.opacity = '0';
    document.body.appendChild(el);
    el.select();
    try {
      document.execCommand('copy');
      showToast(prefix + text);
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

  document.addEventListener('DOMContentLoaded', function () {
    bindGlobalActions();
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
