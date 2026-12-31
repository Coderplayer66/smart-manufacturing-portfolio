/* Lightweight zero-dependency click-to-zoom lightbox for engineering figures */
(function () {
  var imgs = document.querySelectorAll("img[data-zoomable]");
  if (!imgs.length) return;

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
})();
