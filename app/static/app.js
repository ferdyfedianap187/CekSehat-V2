/* CekSehat interactive enhancements — progressive, CSP-safe, Flask-friendly */
(function () {
  "use strict";

  var prefersReducedMotion =
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------------- Startup Screen ---------------- */
  function initStartupScreen() {
    var screen = document.getElementById("startupScreen");
    var indicator = document.getElementById("startupIndicator");
    var status = document.getElementById("startupStatus");
    if (!screen || !indicator || !status) return;

    var storageKey = "ceksehat-startup-seen";
    try {
      if (window.sessionStorage.getItem(storageKey) === "1") {
        screen.classList.add("is-hidden");
        return;
      }
    } catch (error) {
      // Continue with the splash screen when storage is unavailable.
    }

    screen.classList.add("is-active");
    var finished = false;

    function showReady() {
      if (finished) return;
      finished = true;
      indicator.classList.add("is-success");
      status.textContent = "Berhasil! CekSehat siap digunakan.";
      screen.classList.add("is-complete");

      window.setTimeout(function () {
        screen.classList.add("is-hidden");
        try {
          window.sessionStorage.setItem(storageKey, "1");
        } catch (error) {
          // The screen can still be dismissed without persistent session storage.
        }
      }, prefersReducedMotion ? 250 : 850);
    }

    // Wait for the page assets to finish loading before showing success.
    if (document.readyState === "complete") {
      window.setTimeout(showReady, 650);
    } else {
      window.addEventListener("load", function () {
        window.setTimeout(showReady, 650);
      }, { once: true });
    }
  }

  /* ---------------- Toast Notification ---------------- */
  var toastTimer = null;
  function showToast(message, type) {
    if (!message) return;
    var kind = ["success", "warn", "error"].indexOf(type) >= 0 ? type : "info";
    var labels = {
      success: { icon: "✓", title: "Berhasil" },
      warn: { icon: "!", title: "Perhatian" },
      error: { icon: "×", title: "Terjadi kesalahan" },
      info: { icon: "i", title: "Informasi" }
    };
    var el = document.getElementById("csToast");
    if (!el) {
      el = document.createElement("div");
      el.id = "csToast";
      el.className = "cs-toast";
      el.innerHTML =
        '<span class="cs-toast-icon" aria-hidden="true"></span>' +
        '<span class="cs-toast-content"><strong class="cs-toast-title"></strong><span class="cs-toast-message"></span></span>' +
        '<button type="button" class="cs-toast-close" aria-label="Tutup notifikasi">×</button>' +
        '<span class="cs-toast-progress" aria-hidden="true"></span>';
      document.body.appendChild(el);
      el.querySelector(".cs-toast-close").addEventListener("click", function () {
        dismissToast(el);
      });
      el.addEventListener("mouseenter", pauseToast);
      el.addEventListener("mouseleave", resumeToast);
      el.addEventListener("focusin", pauseToast);
      el.addEventListener("focusout", resumeToast);
    }
    if (toastTimer) window.clearTimeout(toastTimer);
    el.className = "cs-toast is-visible is-" + kind;
    el.querySelector(".cs-toast-icon").textContent = labels[kind].icon;
    el.querySelector(".cs-toast-title").textContent = labels[kind].title;
    el.querySelector(".cs-toast-message").textContent = String(message);
    el.setAttribute("role", kind === "warn" || kind === "error" ? "alert" : "status");
    el.setAttribute("aria-live", kind === "warn" || kind === "error" ? "assertive" : "polite");
    var progress = el.querySelector(".cs-toast-progress");
    progress.style.animation = "none";
    void progress.offsetWidth;
    progress.style.animation = prefersReducedMotion ? "none" : "csToastProgress 4200ms linear forwards";
    el.dataset.remaining = "4200";
    el.dataset.started = String(Date.now());
    el.dataset.paused = "false";
    toastTimer = window.setTimeout(function () { dismissToast(el); }, 4200);
  }

  function dismissToast(el) {
    if (!el) return;
    if (toastTimer) window.clearTimeout(toastTimer);
    toastTimer = null;
    el.classList.remove("is-visible");
  }

  function pauseToast() {
    var el = document.getElementById("csToast");
    if (!el || !el.classList.contains("is-visible") || el.dataset.paused === "true") return;
    var elapsed = Date.now() - Number(el.dataset.started || Date.now());
    var remaining = Math.max(0, Number(el.dataset.remaining || 4200) - elapsed);
    el.dataset.remaining = String(remaining);
    el.dataset.paused = "true";
    if (toastTimer) window.clearTimeout(toastTimer);
    toastTimer = null;
    var progress = el.querySelector(".cs-toast-progress");
    if (progress) progress.style.animationPlayState = "paused";
  }

  function resumeToast() {
    var el = document.getElementById("csToast");
    if (!el || !el.classList.contains("is-visible") || el.dataset.paused !== "true") return;
    var remaining = Number(el.dataset.remaining || 0);
    el.dataset.started = String(Date.now());
    el.dataset.paused = "false";
    var progress = el.querySelector(".cs-toast-progress");
    if (progress) {
      progress.style.animation = "none";
      void progress.offsetWidth;
      progress.style.animation = prefersReducedMotion ? "none" : "csToastProgress " + remaining + "ms linear forwards";
      progress.style.animationPlayState = "running";
    }
    toastTimer = window.setTimeout(function () { dismissToast(el); }, remaining);
  }

  /* ---------------- Mobile Navigation ---------------- */
  function initMobileNav() {
    var toggle = document.querySelector(".nav-toggle");
    var nav = document.getElementById("siteNav");
    if (!toggle || !nav) return;

    function setOpen(open) {
      nav.classList.toggle("open", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.setAttribute("aria-label", open ? "Tutup menu" : "Buka menu");
    }

    toggle.addEventListener("click", function () {
      setOpen(!nav.classList.contains("open"));
    });

    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) setOpen(false);
    });

    document.addEventListener("click", function (e) {
      if (nav.classList.contains("open") && !e.target.closest(".site-header")) {
        setOpen(false);
      }
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) {
        setOpen(false);
        toggle.focus();
      }
    });
  }

  /* ---------------- Complaint Composer ---------------- */
  function initComposer() {
    if (document.getElementById("chatApp")) return;
    var textarea = document.getElementById("keluhan");
    var counter = document.getElementById("charCount");
    var chips = document.querySelectorAll(".example-chip[data-example]");
    if (!textarea) return;

    var maxChars = parseInt(textarea.getAttribute("maxlength") || "1000", 10);

    function resize() {
      textarea.style.height = "auto";
      var next = Math.min(Math.max(textarea.scrollHeight, 112), 260);
      textarea.style.height = next + "px";
    }

    function updateCounter() {
      if (!counter) return;
      var len = textarea.value.length;
      counter.textContent = len + " / " + maxChars + " karakter";
      counter.classList.toggle("is-warn", len >= maxChars * 0.85 && len < maxChars);
      counter.classList.toggle("is-limit", len >= maxChars);
    }

    textarea.addEventListener("input", function () {
      resize();
      updateCounter();
    });

    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var text = chip.getAttribute("data-example") || "";
        textarea.value = text;
        resize();
        updateCounter();
        textarea.focus();
        chips.forEach(function (c) {
          c.classList.toggle("is-selected", c === chip);
        });
        showToast("Contoh keluhan dimasukkan. Kamu bisa mengubahnya sesuai kondisi.");
      });
    });

    resize();
    updateCounter();
  }

  /* ---------------- Red Flags Checklist ---------------- */
  function initRedFlags() {
    var boxes = document.querySelectorAll('input[type="checkbox"][name="bahaya"]');
    if (!boxes.length) return;
    var exclusive = document.querySelector('input[type="checkbox"][name="bahaya"][data-exclusive]');

    function syncCards() {
      boxes.forEach(function (box) {
        var card = box.closest(".check-card");
        if (card) card.classList.toggle("is-checked", box.checked);
      });
    }

    boxes.forEach(function (box) {
      box.addEventListener("change", function () {
        if (box === exclusive && box.checked) {
          boxes.forEach(function (other) {
            if (other !== exclusive) other.checked = false;
          });
        } else if (box !== exclusive && box.checked && exclusive) {
          exclusive.checked = false;
        }
        syncCards();
      });
    });

    var form = boxes[0].closest("form");
    if (form) {
      form.addEventListener("submit", function (e) {
        var anyChecked = Array.prototype.some.call(boxes, function (b) {
          return b.checked;
        });
        if (!anyChecked) {
          e.preventDefault();
          showToast("Pilih salah satu tanda bahaya atau pilih 'Tidak ada satu pun'.", "warn");
          boxes[0].focus();
        }
      });
    }

    syncCards();
  }

  /* ---------------- Symptom Confirmation Cards ---------------- */
  function initSymptomConfirmation() {
    var rows = document.querySelectorAll(".symptom-row");
    var countEl = document.getElementById("answeredCount");
    var progressBar = document.getElementById("confirmProgressBar");
    if (!rows.length) return;

    function updateRowState(row) {
      var checked = row.querySelector('input[type="radio"]:checked');
      row.classList.remove("state-ya", "state-tidak", "state-tidak_yakin", "is-answered");
      if (checked) {
        row.classList.add("is-answered", "state-" + checked.value);
      }
      return Boolean(checked);
    }

    function updateSummary() {
      var answered = 0;
      rows.forEach(function (row) {
        if (updateRowState(row)) answered += 1;
      });
      if (countEl) countEl.textContent = String(answered);
      if (progressBar) {
        var pct = Math.round((answered / rows.length) * 100);
        progressBar.style.width = pct + "%";
      }
    }

    rows.forEach(function (row) {
      var radios = row.querySelectorAll('input[type="radio"]');
      radios.forEach(function (radio) {
        radio.addEventListener("change", function () {
          updateSummary();
          if (!prefersReducedMotion) {
            row.classList.remove("just-picked");
            void row.offsetWidth;
            row.classList.add("just-picked");
          }
        });
      });
    });

    updateSummary();
  }

  /* ---------------- Follow-up Question Radio Feedback ---------------- */
  function initFollowupQuestion() {
    var form = document.querySelector(".question-form");
    if (!form) return;
    var options = form.querySelectorAll('.next-question input[type="radio"][name="jawaban"]');
    options.forEach(function (radio) {
      radio.addEventListener("change", function () {
        var card = form.querySelector(".next-question");
        if (card) card.classList.add("has-selection");
      });
    });
  }

  /* ---------------- Form Loading & Double-Submit Guard ---------------- */
  function initFormLoading() {
    var forms = document.querySelectorAll("form[data-loading-text]");
    forms.forEach(function (form) {
      form.addEventListener("submit", function (e) {
        if (e.defaultPrevented) return;
        if (form.dataset.submitting === "true") {
          e.preventDefault();
          return;
        }
        var submitter = e.submitter || form.querySelector(".submit-button");
        var isNoValidate = submitter && submitter.hasAttribute("formnovalidate");
        if (!isNoValidate && typeof form.checkValidity === "function" && !form.checkValidity()) {
          return;
        }

        form.dataset.submitting = "true";
        form.classList.add("is-submitting");
        form.setAttribute("aria-busy", "true");

        if (submitter && submitter.classList.contains("submit-button")) {
          var label = submitter.querySelector(".button-label") || submitter;
          var loadingText = form.getAttribute("data-loading-text") || "Memproses…";
          label.textContent = loadingText;
          submitter.classList.add("is-loading");
        }
      });
    });
  }

  /* ---------------- Print Action ---------------- */
  function initPrintButton() {
    var btns = document.querySelectorAll("[data-print]");
    btns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        window.print();
      });
    });
  }

  /* ---------------- Subtle Scroll Reveal ---------------- */
  function initScrollReveal() {
    var items = document.querySelectorAll(".reveal");
    if (!items.length) return;
    if (prefersReducedMotion || typeof window.IntersectionObserver !== "function") {
      items.forEach(function (el) {
        el.classList.add("is-visible");
      });
      return;
    }

    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -24px 0px" }
    );

    items.forEach(function (el) {
      observer.observe(el);
    });
  }

  /* ---------------- ChatGPT/Gemini-Style Conversational App ---------------- */
  function initChatApp() {
    var app = document.getElementById("chatApp");
    if (!app) return;

    var chatUrl = app.getAttribute("data-chat-url");
    var resetUrl = app.getAttribute("data-reset-url");
    var resultUrl = app.getAttribute("data-result-url");
    var csrf = app.getAttribute("data-csrf");
    var messagesEl = document.getElementById("chatMessages");
    var scrollWrap = document.getElementById("chatScrollWrap") || messagesEl;
    var stageLabel = document.getElementById("chatStageLabel");
    var form = document.getElementById("chatForm");
    var input = document.getElementById("keluhan");
    var sendBtn = document.getElementById("chatSendBtn");
    var resetBtn = document.getElementById("chatResetBtn");
    var sidebarToggle = document.getElementById("sidebarToggle");
    var sidebarClose = document.getElementById("sidebarClose");
    var sidebarBackdrop = document.getElementById("sidebarBackdrop");
    var llmConsentCheck = document.getElementById("llmConsentCheck");
    var busy = false;

    var historyList = document.getElementById("historyList");

    function loadHistory() {
      if (!historyList) return;
      fetch("/api/history").then(function (res) {
        if (res.status === 401) return { items: [] };
        return res.json();
      }).then(function (data) {
        historyList.innerHTML = "";
        var items = data.items || [];
        if (!items.length) {
          historyList.appendChild(el("p", "history-empty", "Belum ada riwayat skrining tersimpan."));
          return;
        }
        items.forEach(function (item) {
          var row = el("div", "history-item");
          var open = el("button", "history-open", item.title || "Skrining");
          open.type = "button";
          open.setAttribute("data-history-open", item.id);
          var remove = el("button", "history-delete", "×");
          remove.type = "button";
          remove.setAttribute("aria-label", "Hapus riwayat");
          remove.setAttribute("data-history-delete", item.id);
          row.appendChild(open);
          row.appendChild(remove);
          historyList.appendChild(row);
        });
      }).catch(function () {
        historyList.innerHTML = "";
        historyList.appendChild(el("p", "history-empty", "Riwayat belum dapat dimuat."));
      });
    }

    function openHistory(id) {
      if (busy) return;
      setBusy(true);
      fetch("/api/history/" + encodeURIComponent(id), {
        method: "POST", headers: { "X-CSRF-Token": csrf }
      }).then(function (res) {
        return res.json().then(function (data) { return { ok: res.ok, data: data }; });
      }).then(function (resp) {
        if (!resp.ok) { showToast(resp.data.error || "Riwayat tidak dapat dibuka.", "warn"); return; }
        renderMessages(resp.data.messages || [], resp.data.stage || "awal");
        closeMobileSidebar();
        showToast("Riwayat skrining dibuka.");
      }).catch(function () {
        showToast("Gagal membuka riwayat.", "warn");
      }).finally(function () { setBusy(false); });
    }

    function deleteHistory(id) {
      if (!window.confirm("Hapus riwayat skrining ini?")) return;
      fetch("/api/history/" + encodeURIComponent(id) + "/delete", {
        method: "POST", headers: { "X-CSRF-Token": csrf }
      }).then(function (res) {
        return res.json().then(function (data) { return { ok: res.ok, data: data }; });
      }).then(function (resp) {
        if (!resp.ok) { showToast(resp.data.error || "Riwayat gagal dihapus.", "warn"); return; }
        loadHistory();
        if (resp.data.active_reset) renderMessages(resp.data.messages || [], "awal");
        showToast("Riwayat skrining dihapus.");
      }).catch(function () { showToast("Gagal menghapus riwayat.", "warn"); });
    }

    function scrollToBottom() {
      if (scrollWrap) {
        scrollWrap.scrollTop = scrollWrap.scrollHeight;
      }
    }

    function autoResize() {
      if (!input) return;
      input.style.height = "auto";
      var next = Math.min(Math.max(input.scrollHeight, 42), 150);
      input.style.height = next + "px";
    }

    function closeMobileSidebar() {
      app.classList.remove("is-sidebar-open");
      if (sidebarToggle && window.innerWidth <= 820) {
        sidebarToggle.setAttribute("aria-expanded", "false");
      }
    }

    function toggleSidebar() {
      if (window.innerWidth <= 820) {
        var open = !app.classList.contains("is-sidebar-open");
        app.classList.toggle("is-sidebar-open", open);
        if (sidebarToggle) sidebarToggle.setAttribute("aria-expanded", open ? "true" : "false");
      } else {
        var collapsed = !app.classList.contains("is-sidebar-collapsed");
        app.classList.toggle("is-sidebar-collapsed", collapsed);
        if (sidebarToggle) sidebarToggle.setAttribute("aria-expanded", collapsed ? "false" : "true");
      }
    }

    function updateStageLabel(stage) {
      app.setAttribute("data-stage", stage || "awal");
      if (!stageLabel) return;
      if (stage === "bahaya") stageLabel.textContent = "Pemeriksaan Keselamatan";
      else if (stage === "tanya") stageLabel.textContent = "Pertanyaan Lanjutan • Aktif";
      else if (stage === "selesai") stageLabel.textContent = "Skrining Selesai";
      else if (stage === "darurat") stageLabel.textContent = "Tanda Bahaya Terdeteksi";
      else stageLabel.textContent = "Skrining Awal • Siap Membantu";
    }

    function el(tag, className, text) {
      var node = document.createElement(tag);
      if (className) node.className = className;
      if (text !== undefined && text !== null) node.textContent = text;
      return node;
    }

    function renderMessages(messages, stage) {
      if (!messagesEl) return;
      messagesEl.innerHTML = "";

      messages.forEach(function (msg, idx) {
        var isLast = idx === messages.length - 1;
        if (msg.role === "user") {
          var uRow = el("div", "chat-row is-user");
          uRow.appendChild(el("div", "chat-msg-user", msg.text));
          messagesEl.appendChild(uRow);
          return;
        }

        var bRow = el("div", "chat-row is-bot");
        var avatar = el("span", "chat-avatar", "CS");
        avatar.setAttribute("aria-hidden", "true");
        bRow.appendChild(avatar);

        var bubble = el(
          "div",
          "chat-msg-bot" + (msg.kind === "emergency" ? " is-emergency" : "")
        );

        if (msg.kicker) {
          bubble.appendChild(el("div", "chat-kicker", msg.kicker));
        }
        bubble.appendChild(el("p", "chat-text", msg.text));

        if (msg.kind === "safety_check" && isLast && stage === "bahaya") {
          var sList = el("div", "chat-safety-list");
          (msg.red_flags || []).forEach(function (rf) {
            var btn = el("button", "quick-reply safety-flag-btn", rf.label);
            btn.type = "button";
            btn.setAttribute("data-answer", rf.key);
            sList.appendChild(btn);
          });
          var noneBtn = el("button", "quick-reply is-primary", "Tidak ada satu pun");
          noneBtn.type = "button";
          noneBtn.setAttribute("data-answer", "tidak_ada");
          sList.appendChild(noneBtn);
          bubble.appendChild(sList);
        } else if (msg.kind === "question" && isLast && stage === "tanya") {
          var qr = el("div", "chat-quick-replies");
          qr.setAttribute("data-qid", msg.qid || "");
          [
            { ans: "ya", label: "Ya, saya alami", cls: "quick-reply is-primary" },
            { ans: "tidak", label: "Tidak", cls: "quick-reply" },
            { ans: "tidak_yakin", label: "Tidak yakin", cls: "quick-reply" },
          ].forEach(function (opt) {
            var btn = el("button", opt.cls, opt.label);
            btn.type = "button";
            btn.setAttribute("data-answer", opt.ans);
            qr.appendChild(btn);
          });
          bubble.appendChild(qr);
        } else if (msg.kind === "emergency" && msg.emergency) {
          var eBox = el("div", "chat-emergency-box");
          eBox.setAttribute("role", "alert");
          eBox.appendChild(
            el(
              "strong",
              null,
              "Perhatian: ada tanda bahaya. Hentikan skrining dan cari bantuan medis segera."
            )
          );
          var ul = document.createElement("ul");
          (msg.emergency.tanda || []).forEach(function (t) {
            ul.appendChild(el("li", null, t));
          });
          eBox.appendChild(ul);
          if (msg.emergency.jiwa) {
            var jiwaP = el("p", null, "Jangan hadapi ini sendirian. Minta orang yang kamu percaya menemanimu sekarang dan jauhkan benda atau obat yang bisa digunakan untuk menyakiti diri. Jika kamu merasa tidak aman, minta pendamping membawamu ke IGD terdekat.");
            eBox.appendChild(jiwaP);
          }
          bubble.appendChild(eBox);
        } else if (msg.kind === "result" && msg.result) {
          var rBox = el("div", "chat-result-box");
          var res = msg.result;
          if (res.ok && res.utama) {
            rBox.appendChild(el("div", "chat-result-title", res.utama.name));
            rBox.appendChild(el("p", "chat-result-summary", res.utama.summary));
            var adv = el(
              "div",
              "chat-result-advice" + (res.utama.care === "segera" ? " is-urgent" : "")
            );
            adv.appendChild(
              el(
                "strong",
                null,
                res.utama.care === "segera"
                  ? "Sebaiknya periksa hari ini: "
                  : "Saran tindak lanjut: "
              )
            );
            adv.appendChild(document.createTextNode(res.utama.advice));
            rBox.appendChild(adv);
            if (res.cocok && res.cocok.length) {
              var metaP = el("p", "chat-result-meta");
              metaP.appendChild(el("strong", null, "Gejala cocok: "));
              metaP.appendChild(document.createTextNode(res.cocok.join(", ")));
              rBox.appendChild(metaP);
            }
          } else {
            rBox.appendChild(
              el("div", "chat-result-title", "Skrining belum dapat memberikan hasil yang memadai")
            );
            rBox.appendChild(
              el("p", "chat-result-summary", (res.alasan || []).join(" "))
            );
          }
          rBox.appendChild(
            el(
              "p",
              "chat-result-disclaimer",
              "Informasi ini merupakan skrining awal, bukan diagnosis medis."
            )
          );
          var rActions = el("div", "chat-result-actions");
          var link = el("a", "button button-small", "Lihat ringkasan lengkap");
          link.href = resultUrl;
          var newBtn = el("button", "button button-small button-quiet", "Skrining baru");
          newBtn.type = "button";
          newBtn.setAttribute("data-reset-chat", "true");
          rActions.appendChild(link);
          rActions.appendChild(newBtn);
          rBox.appendChild(rActions);
          bubble.appendChild(rBox);
        }

        bRow.appendChild(bubble);
        messagesEl.appendChild(bRow);
      });

      updateStageLabel(stage);
      scrollToBottom();
    }

    // Animate only the newest plain-text bot reply after the server has
    // completed screening. This is presentation-only; it never delays the API.
    function animateLatestBotMessage() {
      if (prefersReducedMotion || !messagesEl) return;
      var rows = messagesEl.querySelectorAll(".chat-row.is-bot:not(.is-typing)");
      if (!rows.length) return;
      var lastRow = rows[rows.length - 1];
      var textEl = lastRow.querySelector(".chat-text");
      if (!textEl) return;
      var fullText = textEl.textContent || "";
      if (fullText.length < 2 || fullText.length > 700) return;
      textEl.textContent = "";
      var index = 0;
      var step = function () {
        index = Math.min(index + 3, fullText.length);
        textEl.textContent = fullText.slice(0, index);
        if (index < fullText.length) {
          window.setTimeout(step, 12);
        } else {
          scrollToBottom();
        }
      };
      step();
    }

    function appendTyping(userPreview) {
      if (!messagesEl) return;
      if (userPreview) {
        var uRow = el("div", "chat-row is-user");
        uRow.appendChild(el("div", "chat-msg-user", userPreview));
        messagesEl.appendChild(uRow);
      }
      var bRow = el("div", "chat-row is-bot is-typing");
      var avatar = el("span", "chat-avatar", "CS");
      avatar.setAttribute("aria-hidden", "true");
      var bubble = el("div", "chat-msg-bot");
      var dots = el("div", "chat-typing");
      dots.setAttribute("role", "status");
      dots.setAttribute("aria-label", "CekSehat sedang mengetik");
      dots.appendChild(document.createElement("span"));
      dots.appendChild(document.createElement("span"));
      dots.appendChild(document.createElement("span"));
      bubble.appendChild(dots);
      bRow.appendChild(avatar);
      bRow.appendChild(bubble);
      messagesEl.appendChild(bRow);
      scrollToBottom();
    }

    function setBusy(state) {
      busy = state;
      if (sendBtn) {
        sendBtn.disabled = state;
        sendBtn.textContent = state ? "..." : "Kirim";
      }
      if (messagesEl) {
        messagesEl.querySelectorAll(".quick-reply[data-answer]").forEach(function (button) {
          button.disabled = state;
          button.setAttribute("aria-disabled", state ? "true" : "false");
        });
      }
    }

    function sendTurn(messageText, quickAnswer) {
      if (busy) return;
      var trimmed = (messageText || "").trim();
      if (!trimmed && !quickAnswer) {
        showToast("Ketik keluhan atau jawaban terlebih dahulu.", "warn");
        if (input) input.focus();
        return;
      }

      var preview = trimmed || {
        ya: "Ya, saya alami",
        tidak: "Tidak",
        tidak_yakin: "Tidak yakin",
        tidak_ada: "Tidak ada satu pun",
      }[quickAnswer] || "Melaporkan tanda bahaya";

      setBusy(true);
      if (input && !quickAnswer) {
        input.value = "";
        autoResize();
      }
      appendTyping(preview);

      fetch(chatUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRF-Token": csrf,
        },
        body: JSON.stringify({
          message: trimmed,
          quick_answer: quickAnswer || null,
          llm_consent: llmConsentCheck ? Boolean(llmConsentCheck.checked) : false,
        }),
      })
        .then(function (res) {
          return res.json().then(function (data) {
            return { ok: res.ok, data: data };
          });
        })
        .then(function (resp) {
          if (!resp.ok) {
            showToast(resp.data.error || "Terjadi kendala saat memproses pesan.", "warn");
            var typingRow = messagesEl.querySelector(".is-typing");
            if (typingRow) typingRow.remove();
            return;
          }
          renderMessages(resp.data.messages || [], resp.data.stage);
          animateLatestBotMessage();
          loadHistory();
        })
        .catch(function () {
          showToast("Koneksi terganggu. Silakan coba lagi.", "warn");
          var typingRow = messagesEl.querySelector(".is-typing");
          if (typingRow) typingRow.remove();
        })
        .finally(function () {
          setBusy(false);
          if (input) input.focus();
        });
    }

    function resetChat() {
      if (busy) return;
      setBusy(true);
      fetch(resetUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRF-Token": csrf,
        },
        body: "{}",
      })
        .then(function (res) {
          return res.json();
        })
        .then(function (data) {
          renderMessages(data.messages || [], data.stage || "awal");
          loadHistory();
          if (input) {
            input.value = "";
            autoResize();
            input.focus();
          }
          showToast("Sesi percakapan baru dimulai.");
        })
        .catch(function () {
          showToast("Gagal memulai sesi baru.", "warn");
        })
        .finally(function () {
          setBusy(false);
        });
    }

    if (form) {
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        sendTurn(input ? input.value : "", null);
      });
    }

    if (input) {
      input.addEventListener("input", autoResize);
      input.addEventListener("keydown", function (e) {
        if (e.key === "Enter" && !e.shiftKey) {
          e.preventDefault();
          sendTurn(input.value, null);
        }
      });
      autoResize();
    }

    if (historyList) {
      historyList.addEventListener("click", function (e) {
        var openBtn = e.target.closest("[data-history-open]");
        if (openBtn) { openHistory(openBtn.getAttribute("data-history-open")); return; }
        var deleteBtn = e.target.closest("[data-history-delete]");
        if (deleteBtn) deleteHistory(deleteBtn.getAttribute("data-history-delete"));
      });
      loadHistory();
    }

    if (messagesEl) {
      messagesEl.addEventListener("click", function (e) {
        var stBtn = e.target.closest(".starter-chip[data-starter]");
        if (stBtn) {
          sendTurn(stBtn.getAttribute("data-starter"), null);
          return;
        }
        var qrBtn = e.target.closest(".quick-reply[data-answer]");
        if (qrBtn) {
          sendTurn("", qrBtn.getAttribute("data-answer"));
          return;
        }
        var rstBtn = e.target.closest("[data-reset-chat]");
        if (rstBtn) {
          resetChat();
        }
      });
    }

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        closeMobileSidebar();
        resetChat();
      });
    }

    if (sidebarToggle) {
      sidebarToggle.addEventListener("click", toggleSidebar);
    }

    if (sidebarClose) {
      sidebarClose.addEventListener("click", closeMobileSidebar);
    }

    if (sidebarBackdrop) {
      sidebarBackdrop.addEventListener("click", closeMobileSidebar);
    }

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && app.classList.contains("is-sidebar-open")) {
        closeMobileSidebar();
      }
    });

    var focusChatLink = app.querySelector("[data-focus-chat]");
    if (focusChatLink) {
      focusChatLink.addEventListener("click", function (e) {
        e.preventDefault();
        closeMobileSidebar();
        if (input) input.focus();
      });
    }

    scrollToBottom();
  }

  function initAboutSidebar() {
    var layout = document.getElementById("aboutLayout");
    if (!layout) return;
    var toggle = document.getElementById("sidebarToggle");
    var close = document.getElementById("sidebarClose");
    var backdrop = document.getElementById("sidebarBackdrop");
    var mobile = window.matchMedia("(max-width: 760px)");

    function setOpen(open) {
      layout.classList.toggle("is-sidebar-collapsed", !open && !mobile.matches);
      layout.classList.toggle("is-sidebar-open", open && mobile.matches);
      if (toggle) {
        toggle.setAttribute("aria-expanded", open ? "true" : "false");
        toggle.setAttribute("aria-label", open ? "Tutup sidebar" : "Buka sidebar");
      }
    }

    setOpen(!mobile.matches);
    if (toggle) toggle.addEventListener("click", function () {
      var isOpen = mobile.matches
        ? layout.classList.contains("is-sidebar-open")
        : !layout.classList.contains("is-sidebar-collapsed");
      setOpen(!isOpen);
    });
    if (close) close.addEventListener("click", function () { setOpen(false); });
    if (backdrop) backdrop.addEventListener("click", function () { setOpen(false); });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && mobile.matches && layout.classList.contains("is-sidebar-open")) {
        setOpen(false);
        if (toggle) toggle.focus();
      }
    });
    mobile.addEventListener("change", function (event) { setOpen(!event.matches); });
  }

  function initSidebarProfileMenu() {
    var menus = document.querySelectorAll(".sidebar-profile-menu");
    if (!menus.length) return;
    document.addEventListener("click", function (event) {
      menus.forEach(function (menu) {
        if (!menu.contains(event.target)) menu.removeAttribute("open");
      });
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        menus.forEach(function (menu) { menu.removeAttribute("open"); });
      }
    });
  }

  function initProfilePhoto() {
    var input = document.getElementById("avatar");
    var preview = document.getElementById("avatarPreview");
    var fallback = document.getElementById("avatarFallback");
    var fileName = document.getElementById("avatarFileName");
    if (!input || !preview) return;
    input.addEventListener("change", function () {
      var file = input.files && input.files[0];
      if (!file) return;
      if (file.size > 2 * 1024 * 1024) {
        input.value = "";
        window.alert("Ukuran foto maksimal 2 MB.");
        return;
      }
      if (!/^image\/(jpeg|png|webp)$/.test(file.type)) {
        input.value = "";
        window.alert("Pilih foto berformat JPG, PNG, atau WebP.");
        return;
      }
      preview.src = URL.createObjectURL(file);
      preview.hidden = false;
      if (fallback) fallback.hidden = true;
      if (fileName) fileName.textContent = file.name;
    });
  }

  /* ---------------- Interactive Screening Result ---------------- */
  function initResultInteractions() {
    var result = document.querySelector(".result-shell");
    if (!result) return;

    result.querySelectorAll("[data-result-target]").forEach(function (button) {
      button.addEventListener("click", function () {
        var target = document.getElementById(button.getAttribute("data-result-target"));
        if (!target) return;
        target.scrollIntoView({ behavior: prefersReducedMotion ? "auto" : "smooth", block: "center" });
        target.classList.remove("is-highlighted");
        void target.offsetWidth;
        target.classList.add("is-highlighted");
        window.setTimeout(function () { target.classList.remove("is-highlighted"); }, 1300);
      });
    });

    result.querySelectorAll(".alternative-card").forEach(function (card, index) {
      var summary = card.querySelector("p");
      if (!summary) return;
      var toggle = document.createElement("button");
      toggle.type = "button";
      toggle.className = "alternative-toggle";
      toggle.textContent = "Lihat ringkasan";
      toggle.setAttribute("aria-expanded", "false");
      toggle.setAttribute("aria-controls", "alternativeSummary" + index);
      summary.id = "alternativeSummary" + index;
      summary.hidden = true;
      card.appendChild(toggle);
      toggle.addEventListener("click", function () {
        var expanded = toggle.getAttribute("aria-expanded") === "true";
        toggle.setAttribute("aria-expanded", expanded ? "false" : "true");
        summary.hidden = expanded;
        toggle.textContent = expanded ? "Lihat ringkasan" : "Tutup ringkasan";
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initStartupScreen();
    initProfilePhoto();
    initSidebarProfileMenu();
    initAboutSidebar();
    initMobileNav();
    initChatApp();
    initComposer();
    initRedFlags();
    initSymptomConfirmation();
    initFollowupQuestion();
    initFormLoading();
    initPrintButton();
    initResultInteractions();
    initScrollReveal();
  });
})();
