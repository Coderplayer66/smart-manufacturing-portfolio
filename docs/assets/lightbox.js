/* Zero-dependency Lightbox, Segmented Control Tabs & Scroll-Spy Navigation */
(function () {
  /* 1. Click-to-zoom Lightbox */
  var imgs = document.querySelectorAll("img[data-zoomable]");
  if (imgs.length) {
    var modal = document.createElement("div");
    modal.className = "lightbox";
    modal.setAttribute("role", "dialog");
    modal.setAttribute("aria-modal", "true");
    modal.setAttribute("aria-label", "Enlarged engineering figure");
    modal.innerHTML =
      '<button type="button" class="lightbox-close" aria-label="Close enlarged view">&times;</button>' +
      '<div class="lightbox-inner">' +
      '  <img class="lightbox-img" alt="">' +
      '  <div class="lightbox-caption"></div>' +
      "</div>";
    document.body.appendChild(modal);

    var modalImg = modal.querySelector(".lightbox-img");
    var modalCap = modal.querySelector(".lightbox-caption");
    var closeBtn = modal.querySelector(".lightbox-close");

    function closeModal() {
      modal.classList.remove("open");
      document.body.style.overflow = "";
    }

    imgs.forEach(function (img) {
      img.addEventListener("click", function () {
        modalImg.src = img.currentSrc || img.src;
        modalImg.alt = img.alt || "";
        modalCap.textContent = img.getAttribute("data-caption") || img.alt || "";
        modal.classList.add("open");
        document.body.style.overflow = "hidden";
        closeBtn.focus();
      });
    });

    closeBtn.addEventListener("click", closeModal);
    modal.addEventListener("click", function (e) {
      if (e.target === modal) closeModal();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && modal.classList.contains("open")) closeModal();
    });
  }

  /* 2. Segmented Control Tabs */
  document.querySelectorAll("[data-tab-group]").forEach(function (group) {
    var buttons = group.querySelectorAll(".seg-btn");
    var panels = group.querySelectorAll(".tab-panel");
    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var target = btn.getAttribute("data-tab");
        buttons.forEach(function (b) {
          var active = b === btn;
          b.classList.toggle("active", active);
          b.setAttribute("aria-selected", active ? "true" : "false");
        });
        panels.forEach(function (p) {
          p.classList.toggle("active", p.getAttribute("data-panel") === target);
        });
      });
    });
  });

  /* 3. Sticky Left-Rail Scroll-Spy */
  var railLinks = Array.prototype.slice.call(document.querySelectorAll(".rail-nav a[href^='#']"));
  if (railLinks.length && "IntersectionObserver" in window) {
    var sections = railLinks
      .map(function (a) {
        return document.getElementById(a.getAttribute("href").slice(1));
      })
      .filter(Boolean);

    var setActive = function (id) {
      railLinks.forEach(function (a) {
        a.classList.toggle("active", a.getAttribute("href") === "#" + id);
      });
    };

    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            setActive(entry.target.id);
          }
        });
      },
      { rootMargin: "-18% 0px -65% 0px", threshold: 0 }
    );

    sections.forEach(function (sec) {
      observer.observe(sec);
    });
    if (sections.length) setActive(sections[0].id);
  }
})();
