(() => {
  const searchInput = document.getElementById("searchInput");
  const grid = document.getElementById("recordsGrid");
  if (!searchInput || !grid) return;

  const cards = [...grid.querySelectorAll(".record-card")];
  const count = document.getElementById("attendanceCount");
  const clearButton = document.getElementById("clearSearch");
  const searchEmpty = document.getElementById("searchEmpty");
  const panel = document.getElementById("photoDetailPanel");
  const detailContent = document.getElementById("detailPhotoContent");
  const modal = document.getElementById("photoModal");
  let visibleCards = [...cards];
  let selectedIndex = -1;
  let lastFocused = null;

  const dataFor = card => ({
    name: card.dataset.name || "",
    photo: card.dataset.photo || "",
    card
  });

  function fitNames() {
    cards.forEach(card => {
      const name = card.querySelector(".record-name");
      if (!name) return;
      name.style.fontSize = "";
      let size = 14;
      while (name.scrollWidth > name.clientWidth && size > 9) {
        size -= 0.5;
        name.style.fontSize = `${size}px`;
      }
    });
  }

  function updateCount() {
    const shown = visibleCards.length;
    count.textContent = `${shown} dari ${cards.length} pegawai`;
    searchEmpty.hidden = shown !== 0;
    clearButton.hidden = !searchInput.value;
  }

  function filterList() {
    const keyword = searchInput.value.trim().toLocaleLowerCase("id");
    visibleCards = [];
    cards.forEach(card => {
      const name = (card.dataset.name || "").toLocaleLowerCase("id");
      const match = name.includes(keyword);
      card.hidden = !match;
      if (match) visibleCards.push(card);
    });
    updateCount();
    fitNames();
    if (selectedIndex >= visibleCards.length) selectedIndex = -1;
    if (selectedIndex >= 0) showSelected(selectedIndex, false);
  }

  function showSelected(index, openMobile = true) {
    if (!visibleCards.length) return;
    selectedIndex = (index + visibleCards.length) % visibleCards.length;
    const item = dataFor(visibleCards[selectedIndex]);
    cards.forEach(card => card.classList.toggle("is-selected", card === item.card));

    const detailPhoto = document.getElementById("detailPhoto");
    detailPhoto.src = item.photo;
    detailPhoto.alt = `Foto ${item.name}`;
    document.getElementById("detailName").textContent = item.name;
    document.getElementById("detailCounter").textContent = `${selectedIndex + 1} / ${visibleCards.length}`;
    document.querySelector(".detail-placeholder").hidden = true;
    detailContent.hidden = false;

    document.getElementById("modalPhoto").src = item.photo;
    document.getElementById("modalPhoto").alt = `Foto ${item.name}`;
    document.getElementById("modalName").textContent = item.name;
    document.getElementById("modalCounter").textContent = `${selectedIndex + 1} / ${visibleCards.length}`;

    if (openMobile) openModal();
  }

  function openModal() {
    lastFocused = document.activeElement;
    modal.classList.add("is-open");
    modal.setAttribute("aria-hidden", "false");
    document.body.classList.add("modal-open");
    document.getElementById("modalClose").focus();
  }

  function closeModal() {
    modal.classList.remove("is-open");
    modal.setAttribute("aria-hidden", "true");
    document.body.classList.remove("modal-open");
    if (lastFocused && typeof lastFocused.focus === "function") lastFocused.focus();
  }

  function move(delta, mobile) {
    if (!visibleCards.length) return;
    showSelected(selectedIndex + delta, false);
    // Keep the full-screen viewer open on both desktop and mobile.
    if (modal.classList.contains("is-open")) {
      modal.classList.add("is-open");
    }
  }

  cards.forEach(card => {
    card.addEventListener("click", () => showSelected(visibleCards.indexOf(card)));
  });
  searchInput.addEventListener("input", filterList);
  searchInput.addEventListener("search", filterList);
  clearButton.addEventListener("click", () => {
    searchInput.value = "";
    filterList();
    searchInput.focus();
  });

  document.getElementById("modalClose").addEventListener("click", closeModal);
  modal.addEventListener("click", event => { if (event.target === modal) closeModal(); });
  document.getElementById("modalPrevious").addEventListener("click", () => move(-1, true));
  document.getElementById("modalNext").addEventListener("click", () => move(1, true));
  document.getElementById("detailPrevious").addEventListener("click", () => move(-1, false));
  document.getElementById("detailNext").addEventListener("click", () => move(1, false));

  document.addEventListener("keydown", event => {
    if (!modal.classList.contains("is-open")) return;
    if (event.key === "Escape") closeModal();
    if (event.key === "ArrowLeft") move(-1, true);
    if (event.key === "ArrowRight") move(1, true);
  });

  window.addEventListener("resize", fitNames);
  filterList();
})();
