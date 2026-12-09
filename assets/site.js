/* Responsive single-nav measurement + lightweight client-side directory & calendar filters */
(function () {
  // Feature-detect native popover support; load polyfill only when absent
  if (!Object.hasOwn(HTMLElement.prototype, "popover")) {
    var s = document.createElement("script");
    s.type = "module";
    s.src = "https://unpkg.com/@oddbird/popover-polyfill@latest/dist/popover.min.js";
    document.head.appendChild(s);
  }

  var header = document.querySelector(".site-header");
  var inner = header && header.querySelector(".header-inner");
  var menu = document.getElementById("site-menu");

  if (header && inner && menu) {
    var lastCollapsedWidth = 0;
    function syncNav() {
      var currentWidth = header.clientWidth;
      var wasWide = header.classList.contains("is-wide");
      if (!wasWide && currentWidth <= lastCollapsedWidth) return;

      var wasOpen = !wasWide && menu.matches && menu.matches(":popover-open");
      header.classList.add("is-measuring", "is-wide");
      menu.removeAttribute("popover");
      var fits = inner.scrollWidth <= inner.clientWidth + 2;

      if (fits) {
        lastCollapsedWidth = 0;
      } else {
        header.classList.remove("is-wide");
        menu.setAttribute("popover", "auto");
        lastCollapsedWidth = currentWidth;
        if (wasOpen && typeof menu.showPopover === "function") {
          try { menu.showPopover(); } catch (e) {}
        }
      }
      requestAnimationFrame(function () {
        header.classList.remove("is-measuring");
      });
    }

    syncNav();
    if ("ResizeObserver" in window) {
      var ro = new ResizeObserver(syncNav);
      ro.observe(header);
      ro.observe(menu);
    } else {
      window.addEventListener("resize", syncNav);
    }
  }

  // Normalize Romanian diacritics for forgiving search filtering
  function norm(str) {
    return (str || "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "");
  }

  var searchInput = document.querySelector("[data-filter-input]");
  if (searchInput) {
    var items = Array.prototype.slice.call(document.querySelectorAll("[data-filter-item]"));
    var status = document.querySelector("[data-filter-status]");
    var total = items.length;
    searchInput.addEventListener("input", function () {
      var q = norm(searchInput.value.trim());
      var shown = 0;
      for (var i = 0; i < items.length; i++) {
        var hay = items[i].getAttribute("data-search") || "";
        var match = !q || hay.indexOf(q) !== -1;
        items[i].hidden = !match;
        if (match) shown++;
      }
      if (status) {
        status.textContent = q ? (shown + " din " + total) : (total + " lăcașuri");
      }
    });
  }

  // Calendar filter buttons
  var calButtons = document.querySelectorAll("[data-cal-filter]");
  if (calButtons.length) {
    var days = document.querySelectorAll("[data-cal-day]");
    calButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var mode = btn.getAttribute("data-cal-filter");
        calButtons.forEach(function (b) {
          b.setAttribute("aria-pressed", b === btn ? "true" : "false");
        });
        days.forEach(function (el) {
          var show =
            mode === "all" ||
            (mode === "red" && el.getAttribute("data-red") === "1") ||
            (mode === "fish" && el.getAttribute("data-fish") === "1");
          el.hidden = !show;
        });
      });
    });
  }
})();
