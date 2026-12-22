/* AthletiQ — global behaviour (no inline scripts, CSP-friendly). */
(function () {
  "use strict";

  function renderIcons() {
    if (window.lucide && typeof window.lucide.createIcons === "function") {
      window.lucide.createIcons();
    }
  }

  function dismissToast(toast) {
    if (!toast || toast.classList.contains("is-leaving")) return;
    toast.classList.add("is-leaving");
    setTimeout(function () { toast.remove(); }, 220);
  }

  function initToasts() {
    document.querySelectorAll(".aq-toast").forEach(function (toast) {
      var close = toast.querySelector(".aq-toast__close");
      if (close) close.addEventListener("click", function () { dismissToast(toast); });
      // Errors stay until dismissed; everything else fades after 6s.
      if (!toast.classList.contains("aq-toast--error")) {
        setTimeout(function () { dismissToast(toast); }, 6000);
      }
    });
  }

  // Prevent accidental double submission on forms marked data-submit-once.
  function initSubmitOnce() {
    document.querySelectorAll("form[data-submit-once]").forEach(function (form) {
      form.addEventListener("submit", function () {
        var btn = form.querySelector('button[type="submit"]');
        if (btn) {
          btn.classList.add("is-loading");
          btn.setAttribute("aria-busy", "true");
          setTimeout(function () { btn.disabled = true; }, 0);
        }
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    renderIcons();
    initToasts();
    initSubmitOnce();
  });
})();
