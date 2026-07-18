(function () {
  const FILE_NAMES = {
    v1: "article_v1.md",
    v2: "article_v2.md",
    debate: "debate.md",
    engagement: "engagement_feedback.md",
  };
  const TAB_ORDER = ["v2", "v1", "debate", "engagement"];

  const titleEl = document.getElementById("article-title");
  const themeEl = document.getElementById("article-theme");
  const dateEl = document.getElementById("article-date");
  const tabRow = document.getElementById("tab-row");
  const statusEl = document.getElementById("article-status");
  const bodyEl = document.getElementById("article-body");
  const fileLinksEl = document.getElementById("file-links");

  function dateFormatter(iso) {
    if (!iso) return "";
    const [y, m, d] = iso.split("-");
    return `${y}年${m}月${d}日`;
  }

  function getSlug() {
    return new URLSearchParams(window.location.search).get("slug") || "";
  }

  const slug = getSlug();
  const item = SITE_DATA.find((x) => x.slug === slug);

  if (!item) {
    titleEl.textContent = "書物が見つかりません";
    statusEl.textContent = "指定された記事は見当たりませんでした。書庫の一覧から探し直してください。";
    statusEl.className = "article-error";
    tabRow.hidden = true;
  } else {
    document.title = `${item.title} — 異分野結合の書庫`;
    titleEl.textContent = item.title;
    if (item.theme) {
      themeEl.textContent = item.theme;
      themeEl.hidden = false;
    }
    dateEl.textContent = dateFormatter(item.date);

    tabRow.hidden = false;
    const buttons = {};
    TAB_ORDER.forEach((key) => {
      const btn = tabRow.querySelector(`[data-file="${key}"]`);
      buttons[key] = btn;
      if (!item.files || !item.files[key]) {
        btn.disabled = true;
      } else {
        btn.addEventListener("click", () => loadTab(key));
      }
    });

    const cache = {};

    function basePath() {
      return `contents/${item.slug}/`;
    }

    async function loadTab(key) {
      Object.values(buttons).forEach((b) => b.classList.remove("active"));
      if (buttons[key]) buttons[key].classList.add("active");

      bodyEl.innerHTML = "";
      statusEl.hidden = false;
      statusEl.className = "article-loading";
      statusEl.textContent = "書庫から取り出しています。少々お待ちください…";
      fileLinksEl.hidden = true;

      try {
        if (!cache[key]) {
          const res = await fetch(basePath() + FILE_NAMES[key]);
          if (!res.ok) throw new Error(`HTTP ${res.status}`);
          cache[key] = await res.text();
        }
        statusEl.hidden = true;
        bodyEl.innerHTML = window.marked.parse(cache[key]);

        const rawUrl = basePath() + FILE_NAMES[key];
        fileLinksEl.innerHTML = `原文（Markdown）: <a href="${rawUrl}" target="_blank" rel="noopener">${FILE_NAMES[key]}</a>`;
        fileLinksEl.hidden = false;
      } catch (err) {
        statusEl.hidden = false;
        statusEl.className = "article-error";
        statusEl.textContent = "本文の読み込みに失敗しました。GitHub Pages上で開くか、しばらくしてから再度お試しください。";
      }
    }

    const defaultTab = TAB_ORDER.find((key) => item.files && item.files[key]);
    if (defaultTab) {
      loadTab(defaultTab);
    } else {
      statusEl.className = "article-error";
      statusEl.textContent = "この書物にはまだ読める本文がないようです。";
    }
  }
})();
