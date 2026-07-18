(function () {
  const shelf = document.getElementById("shelf");
  const emptyState = document.getElementById("empty");
  const searchInput = document.getElementById("search-input");
  const searchMeta = document.getElementById("search-meta");

  const FILE_LABELS = {
    v2: "完成版",
    v1: "初稿",
    debate: "議論ログ",
    engagement: "読者反応",
  };

  const dateFormatter = (iso) => {
    if (!iso) return "";
    const [y, m, d] = iso.split("-");
    return `${y}年${m}月${d}日`;
  };

  function stampsFor(files) {
    return Object.keys(FILE_LABELS)
      .filter((key) => files && files[key])
      .map((key) => `<span class="book-stamp">${FILE_LABELS[key]}</span>`)
      .join("");
  }

  function cardHtml(item) {
    const theme = item.theme
      ? `<p class="book-theme">${escapeHtml(item.theme)}</p>`
      : "";
    return `
      <article class="book-card">
        <div class="book-spine" aria-hidden="true"></div>
        <div class="book-body">
          <a class="book-title" href="article.html?slug=${encodeURIComponent(item.slug)}">${escapeHtml(item.title)}</a>
          ${theme}
          <div class="book-meta">
            <span class="book-date">${dateFormatter(item.date)}</span>
            ${stampsFor(item.files)}
          </div>
        </div>
        <a class="book-side" href="article.html?slug=${encodeURIComponent(item.slug)}" aria-label="開く">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M4 6c2.3-1 4.9-1.2 7.3 0v12.3c-2.4-1.2-5-1-7.3 0z"/>
            <path d="M20 6c-2.3-1-4.9-1.2-7.3 0v12.3c2.4-1.2 5-1 7.3 0z"/>
          </svg>
        </a>
      </article>
    `;
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function render(items) {
    shelf.innerHTML = items.map(cardHtml).join("");
    emptyState.hidden = items.length > 0;
    searchMeta.textContent = `${items.length} / ${SITE_DATA.length} 冊`;
  }

  function normalize(str) {
    return String(str || "").toLowerCase();
  }

  function search(query) {
    const q = normalize(query).trim();
    if (!q) return SITE_DATA;
    const terms = q.split(/\s+/);
    return SITE_DATA.filter((item) => {
      const haystack = normalize(`${item.title} ${item.theme} ${item.slug}`);
      return terms.every((t) => haystack.includes(t));
    });
  }

  searchInput.addEventListener("input", (e) => {
    render(search(e.target.value));
  });

  render(SITE_DATA);
})();
