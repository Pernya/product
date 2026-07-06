
const app = document.querySelector("#app");
const tg = window.Telegram?.WebApp;
if (tg) {
  tg.ready();
  tg.expand();
  document.documentElement.classList.add("telegram-webapp");
}

const state = {
  data: null,
  discipline: null,
  tab: "home",
  query: "",
  cardIndex: 0,
  answered: null,
  showAnswer: false,
  cardKind: "all",
};

const progressKey = (slug) => `ucp-miniapp-progress:${slug}`;

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function inlineMd(value) {
  let text = escapeHtml(value);
  text = text.replace(/\[\[([^\]|]+)\|([^\]]+)\]\]/g, "$2");
  text = text.replace(/\[\[([^\]]+)\]\]/g, "$1");
  text = text.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  text = text.replace(/`([^`]+)`/g, "<code>$1</code>");
  text = text.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noreferrer">$1</a>');
  return text;
}

function renderMarkdown(markdown) {
  const lines = String(markdown || "").split(/\r?\n/);
  const out = [];
  let list = null;
  let table = [];

  const closeList = () => {
    if (list) {
      out.push(`</${list}>`);
      list = null;
    }
  };
  const closeTable = () => {
    if (!table.length) return;
    const rows = table.filter((row) => !/^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$/.test(row));
    if (rows.length) {
      out.push("<table>");
      rows.forEach((row, idx) => {
        const cells = row.replace(/^\||\|$/g, "").split("|").map((cell) => cell.trim());
        const tag = idx === 0 ? "th" : "td";
        out.push(`<tr>${cells.map((cell) => `<${tag}>${inlineMd(cell)}</${tag}>`).join("")}</tr>`);
      });
      out.push("</table>");
    }
    table = [];
  };

  for (const raw of lines) {
    const line = raw.trimEnd();
    if (/^\s*\|.+\|\s*$/.test(line)) {
      closeList();
      table.push(line);
      continue;
    }
    closeTable();
    if (!line.trim()) {
      closeList();
      continue;
    }
    const heading = line.match(/^(#{3,5})\s+(.+)$/);
    if (heading) {
      closeList();
      const level = Math.min(4, heading[1].length);
      out.push(`<h${level}>${inlineMd(heading[2])}</h${level}>`);
      continue;
    }
    if (/^>\s?/.test(line)) {
      closeList();
      out.push(`<blockquote>${inlineMd(line.replace(/^>\s?/, ""))}</blockquote>`);
      continue;
    }
    const unordered = line.match(/^\s*[-*]\s+(.+)$/);
    if (unordered) {
      if (list !== "ul") {
        closeList();
        out.push("<ul>");
        list = "ul";
      }
      out.push(`<li>${inlineMd(unordered[1])}</li>`);
      continue;
    }
    const ordered = line.match(/^\s*\d+\.\s+(.+)$/);
    if (ordered) {
      if (list !== "ol") {
        closeList();
        out.push("<ol>");
        list = "ol";
      }
      out.push(`<li>${inlineMd(ordered[1])}</li>`);
      continue;
    }
    closeList();
    out.push(`<p>${inlineMd(line)}</p>`);
  }
  closeList();
  closeTable();
  return out.join("\n");
}

function setHash(slug, tab = "read") {
  if (!slug) {
    history.replaceState(null, "", "#/");
    return;
  }
  history.replaceState(null, "", `#/d/${slug}/${tab}`);
}

function parseHash() {
  const parts = location.hash.replace(/^#\/?/, "").split("/").filter(Boolean);
  if (parts[0] === "d") {
    state.discipline = parts[1] || state.data.disciplines[0].slug;
    state.tab = parts[2] || "read";
  } else {
    state.discipline = null;
    state.tab = "home";
  }
}

function stats() {
  const disciplines = state.data.disciplines;
  return {
    disciplines: disciplines.length,
    sections: disciplines.reduce((sum, item) => sum + item.stats.sections, 0),
    cards: disciplines.reduce((sum, item) => sum + item.stats.cards, 0),
  };
}

function currentDiscipline() {
  return state.data.disciplines.find((item) => item.slug === state.discipline) || state.data.disciplines[0];
}

function providerOf(item) {
  const path = item.course_dir || item.source_path || "";
  if (path.includes("/Бауманка/")) return "Бауманка";
  if (path.includes("/ВШЭ/")) return "ВШЭ";
  return "UCP";
}

function sourceLabel(item) {
  return item.source_kind === "vault-course-folder" ? "vault course" : "curated snapshot";
}

function groupedDisciplines() {
  const groups = new Map();
  for (const item of state.data.disciplines) {
    const provider = providerOf(item);
    if (!groups.has(provider)) groups.set(provider, []);
    groups.get(provider).push(item);
  }
  return [...groups.entries()].map(([provider, items]) => ({ provider, items }));
}

function courseReadiness(item) {
  const cards = item.stats.cards || 0;
  const sections = item.stats.sections || 0;
  if (cards > 0 && sections >= 12) return "ready";
  if (sections >= 8) return "read";
  return "draft";
}

function readinessText(item) {
  const value = courseReadiness(item);
  if (value === "ready") return "готово к повторению";
  if (value === "read") return "нужно добить карточки";
  return "сырой контур";
}

function shell(inner) {
  const disciplines = state.data.disciplines;
  app.innerHTML = `
    <div class="layout">
      <aside class="rail">
        <div class="brand">
          <div>
            <div class="eyebrow">Obsidian · UCP</div>
            <h1>База знаний</h1>
          </div>
          <div class="readonly">только чтение</div>
        </div>
        <label class="global-search">
          <span>⌕</span>
          <input id="globalSearch" value="${escapeHtml(state.query)}" placeholder="Поиск: метрика, доверие, TOGAF…" autocomplete="off">
        </label>
        <nav class="discipline-list" aria-label="Дисциплины">
          ${disciplines.map((item) => `
            <button class="discipline-tab ${item.slug === state.discipline ? "active" : ""}" data-open="${item.slug}">
              <span class="discipline-mark" style="background:${item.color}">${escapeHtml(item.short)}</span>
              <span>
                <span class="discipline-title">${escapeHtml(item.title)}</span>
                <span class="discipline-meta">${item.stats.sections} разделов · ${item.stats.cards} карточек</span>
              </span>
              <span class="count-pill">${item.stats.exam_cards}</span>
            </button>
          `).join("")}
        </nav>
      </aside>
      <main class="main">${inner}</main>
    </div>
  `;
  bindShell();
}

function bindShell() {
  document.querySelectorAll("[data-open]").forEach((button) => {
    button.addEventListener("click", () => {
      state.discipline = button.dataset.open;
      state.tab = "read";
      state.cardIndex = Number(localStorage.getItem(progressKey(state.discipline)) || 0);
      state.answered = null;
      state.showAnswer = false;
      setHash(state.discipline, "read");
      render();
    });
  });
  const input = document.querySelector("#globalSearch");
  input?.addEventListener("input", (event) => {
    state.query = event.target.value;
    render();
  });
}

function renderHome() {
  const total = stats();
  const sorted = [...state.data.disciplines].sort((a, b) => (b.stats.cards + b.stats.sections) - (a.stats.cards + a.stats.sections));
  const focus = sorted.slice(0, 5);
  shell(`
    <section class="hero">
      <div class="hero-copy">
        <div class="eyebrow">Учебный webapp для Telegram</div>
        <h2>Learning Cockpit</h2>
        <p>Один read-only слой поверх Obsidian: курс, темы, практика, карточки и экспорт. Дизайн теперь работает как LMS-панель, а не как папка markdown-файлов.</p>
      </div>
      <div class="hero-panel">
        <div class="stat-grid">
          <div class="stat"><strong>${total.disciplines}</strong><span>дисциплин</span></div>
          <div class="stat"><strong>${total.sections}</strong><span>разделов</span></div>
          <div class="stat"><strong>${total.cards}</strong><span>карточек</span></div>
        </div>
        <div class="signal-stack">
          <div class="signal"><span>Навигация</span><strong>ВШЭ · Бауманка · UCP</strong></div>
          <div class="signal"><span>Режим</span><strong>read-only snapshot</strong></div>
          <div class="signal"><span>Повторение</span><strong>локальный прогресс</strong></div>
        </div>
        <button class="primary-button" data-open="${state.data.disciplines[0].slug}">Открыть первую дисциплину</button>
      </div>
    </section>
    ${state.query ? renderSearchResults() : `
      <section class="focus-strip">
        <div class="focus-panel">
          <div class="eyebrow">Сегодняшний вход</div>
          <h3>Самые плотные контуры</h3>
          <div class="focus-list">
            ${focus.map((item, idx) => `
              <article class="focus-item" data-open="${item.slug}">
                <span class="focus-index" style="background:${item.color}">${idx + 1}</span>
                <div>
                  <strong>${escapeHtml(item.title)}</strong>
                  <span>${item.stats.sections} разделов · ${item.stats.cards} карточек · ${readinessText(item)}</span>
                </div>
                <span class="mini-pill">${escapeHtml(providerOf(item))}</span>
              </article>
            `).join("")}
          </div>
        </div>
        <div class="focus-panel">
          <div class="eyebrow">Операционный статус</div>
          <h3>Где есть пробелы</h3>
          <p class="muted">Курсы без карточек видны в общем списке, но помечены как read-контур. Их следующий шаг: добавить active recall и экзаменационные вопросы.</p>
          <div class="course-actions">
            <span class="mini-pill">${state.data.disciplines.filter((item) => item.stats.cards > 0).length} с карточками</span>
            <span class="mini-pill">${state.data.disciplines.filter((item) => item.stats.cards === 0).length} без карточек</span>
            <span class="mini-pill">${groupedDisciplines().length} источника</span>
          </div>
        </div>
      </section>
      ${groupedDisciplines().map((group) => `
        <section class="course-lane">
          <div class="lane-head">
            <div>
              <div class="eyebrow">${escapeHtml(group.provider)}</div>
              <h3>${group.provider === "Бауманка" ? "Инженерный трек" : group.provider === "ВШЭ" ? "Университетские дисциплины" : "Кураторские базы"}</h3>
            </div>
            <span class="mini-pill">${group.items.length} курсов</span>
          </div>
          <div class="card-grid">
            ${group.items.map(renderCourseCard).join("")}
          </div>
        </section>
      `).join("")}
    `}
  `);
}

function renderCourseCard(item) {
  return `
    <article class="course-card" data-open="${item.slug}" style="--accent:${item.color}; --accent-soft:${item.color}22">
      <div>
        <div class="course-top">
          <span class="course-code" style="background:${item.color}">${escapeHtml(item.short)}</span>
          <span class="mini-pill">${escapeHtml(readinessText(item))}</span>
        </div>
        <h4>${escapeHtml(item.title)}</h4>
        <p>${escapeHtml(item.description)}</p>
      </div>
      <div class="course-bottom">
        <span class="mini-pill">${escapeHtml(providerOf(item))}</span>
        <span class="mini-pill">${item.stats.sections} разделов</span>
        <span class="mini-pill">${item.stats.cards} карточек</span>
        <span class="mini-pill">${escapeHtml(sourceLabel(item))}</span>
      </div>
    </article>
  `;
}

function renderSearchResults() {
  const q = state.query.trim().toLowerCase();
  if (!q) return "";
  const hits = [];
  for (const discipline of state.data.disciplines) {
    for (const section of discipline.document.sections) {
      const hay = `${discipline.title} ${section.title} ${section.plain}`.toLowerCase();
      if (hay.includes(q)) hits.push({ discipline, section, type: "раздел" });
      if (hits.length >= 24) break;
    }
    for (const card of discipline.cards) {
      const hay = `${card.term} ${card.answer} ${card.topic}`.toLowerCase();
      if (hay.includes(q)) hits.push({ discipline, card, type: "карточка" });
      if (hits.length >= 24) break;
    }
    if (hits.length >= 24) break;
  }
  return `
    <div class="section-head">
      <div>
        <h3>Поиск</h3>
        <div class="muted">Найдено: ${hits.length}. Нажми результат, чтобы открыть дисциплину.</div>
      </div>
    </div>
    <section class="search-results">
      ${hits.length ? hits.map((hit) => `
        <article class="search-hit" data-open="${hit.discipline.slug}">
          <strong>${escapeHtml(hit.discipline.short)} · ${escapeHtml(hit.type)}</strong>
          <div>${escapeHtml(hit.section?.title || hit.card?.term || "")}</div>
          <div class="muted">${escapeHtml(hit.section?.summary || hit.card?.topic || "")}</div>
        </article>
      `).join("") : `<div class="empty">Ничего не найдено. Попробуй другое слово.</div>`}
    </section>
  `;
}

function renderDiscipline() {
  const item = currentDiscipline();
  const tab = state.tab;
  const inner = `
    <section class="discipline-view">
      <div class="course-hero" style="--accent:${item.color}">
        <div>
          <div class="eyebrow">${escapeHtml(item.short)} · ${escapeHtml(providerOf(item))} · ${escapeHtml(sourceLabel(item))}</div>
          <h2>${escapeHtml(item.title)}</h2>
          <p>${escapeHtml(item.description)}</p>
          <div class="course-actions">
            ${item.downloads.base ? `<a class="action-link" href="${item.downloads.base}" download>Скачать базу .md</a>` : ""}
            ${item.downloads.rag ? `<a class="action-link" href="${item.downloads.rag}" download>Скачать RAG .md</a>` : ""}
            <span class="mini-pill">${item.stats.sections} разделов</span>
            <span class="mini-pill">${item.stats.cards} карточек</span>
            <span class="mini-pill">${escapeHtml(readinessText(item))}</span>
          </div>
        </div>
        <aside class="course-score">
          <div class="score-number">${item.stats.sections}</div>
          <div class="score-caption">разделов в текущем snapshot</div>
          <div class="progress-bar"><span style="width:${Math.min(100, Math.max(12, item.stats.cards ? 100 : item.stats.sections * 4))}%"></span></div>
          <div class="score-caption">${item.stats.cards ? `${item.stats.cards} карточек для повторения` : "карточки еще не заведены"}</div>
        </aside>
      </div>
      <div class="tabs">
        <button class="tab-button ${tab === "read" ? "active" : ""}" data-tab="read">Читать</button>
        <button class="tab-button ${tab === "cards" ? "active" : ""}" data-tab="cards">Карточки</button>
        <button class="tab-button ${tab === "export" ? "active" : ""}" data-tab="export">Экспорт</button>
      </div>
      ${tab === "cards" ? renderCards(item) : tab === "export" ? renderExport(item) : renderRead(item)}
    </section>
  `;
  shell(inner);
  document.querySelectorAll("[data-tab]").forEach((button) => {
    button.addEventListener("click", () => {
      state.tab = button.dataset.tab;
      setHash(state.discipline, state.tab);
      render();
    });
  });
  bindToc();
  bindCards(item);
}

function renderRead(item) {
  const sections = state.query.trim()
    ? item.document.sections.filter((section) => `${section.title} ${section.plain}`.toLowerCase().includes(state.query.trim().toLowerCase()))
    : item.document.sections;
  return `
    <div class="read-layout">
      <aside class="toc">
        ${item.document.sections.map((section) => `
          <a href="#/d/${item.slug}/read" data-section="${section.id}">
            <span class="toc-num">${section.number}</span>
            <span>${escapeHtml(section.title)}</span>
          </a>
        `).join("")}
      </aside>
      <div>
        ${item.document.intro ? `<details class="section-card" open><summary><span class="toc-num">0</span><span><h3>Контекст курса</h3><div class="summary">Вводный блок из markdown-экспорта.</div></span><span class="mini-pill">intro</span></summary><div class="section-body">${renderMarkdown(item.document.intro)}</div></details>` : ""}
        ${sections.map((section, idx) => `
          <details class="section-card" id="${section.id}" ${idx < 4 ? "open" : ""}>
            <summary>
              <span class="toc-num" style="background:${item.color}">${section.number}</span>
              <span>
                <h3>${escapeHtml(section.title)}</h3>
                <div class="summary">${escapeHtml(section.summary)}</div>
              </span>
              <span class="mini-pill">${section.subsections.length} подпунктов</span>
            </summary>
            <div class="section-body">${renderMarkdown(section.markdown)}</div>
          </details>
        `).join("") || `<div class="empty">По этому запросу разделов нет.</div>`}
      </div>
    </div>
  `;
}

function bindToc() {
  document.querySelectorAll("[data-section]").forEach((link) => {
    link.addEventListener("click", (event) => {
      event.preventDefault();
      const target = document.getElementById(link.dataset.section);
      if (!target) return;
      target.open = true;
      target.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });
}

function cardsFor(item) {
  let cards = item.cards || [];
  if (state.cardKind !== "all") cards = cards.filter((card) => card.kind === state.cardKind);
  return cards;
}

function renderCards(item) {
  const cards = cardsFor(item);
  const index = Math.max(0, Math.min(state.cardIndex, cards.length - 1));
  const card = cards[index];
  if (!card) return `<div class="empty">Для этой дисциплины пока нет карточек.</div>`;
  const pct = Math.round(((index + 1) / cards.length) * 100);
  return `
    <div class="review-grid">
      <article class="review-card">
        <div class="eyebrow">Карточка ${index + 1} из ${cards.length}</div>
        <h3>${escapeHtml(card.term)}</h3>
        <div class="card-source">
          Дисциплина: ${escapeHtml(item.title)}<br>
          Раздел: ${escapeHtml(card.topic || "без раздела")}<br>
          Источник: ${escapeHtml(card.source_path || card.source || "Obsidian")}
        </div>
        <div class="cloze">${inlineMd(card.cloze)}</div>
        <div class="choice-grid">
          ${(card.choices || []).map((choice) => `
            <button class="choice ${state.answered === choice.label ? (choice.correct === "true" ? "correct" : "wrong") : ""}" data-answer="${choice.label}">
              <strong>${choice.label}.</strong> ${escapeHtml(choice.answer)}
            </button>
          `).join("")}
        </div>
        <div class="answer-panel ${(state.showAnswer || state.answered) ? "visible" : ""}">
          <strong>Правильный ответ: ${escapeHtml(card.cloze_target)}</strong>
          <div>${inlineMd(card.answer)}</div>
        </div>
        <div class="course-actions">
          <button class="primary-button" data-next-card>Следующая</button>
          <button class="action-link" data-show-answer>Показать ответ</button>
          <button class="action-link" data-reset-cards>Сначала</button>
        </div>
      </article>
      <aside class="side-panel">
        <div>
          <div class="eyebrow">Прогресс</div>
          <p class="muted">Прогресс хранится только в этом браузере. Vault не меняется.</p>
          <div class="progress-bar"><span style="width:${pct}%"></span></div>
          <p><strong>${pct}%</strong> текущей подборки</p>
        </div>
        <div class="course-actions">
          <button class="tab-button ${state.cardKind === "all" ? "active" : ""}" data-card-kind="all">Все</button>
          <button class="tab-button ${state.cardKind === "term" ? "active" : ""}" data-card-kind="term">Термины</button>
          <button class="tab-button ${state.cardKind === "exam" ? "active" : ""}" data-card-kind="exam">Экзамен</button>
        </div>
        <div class="muted">
          Формат: в объяснении скрыто ключевое слово. Варианты собраны из ближайшего контекста источника, чтобы не было случайной каши.
        </div>
      </aside>
    </div>
  `;
}

function bindCards(item) {
  if (state.tab !== "cards") return;
  document.querySelectorAll("[data-answer]").forEach((button) => {
    button.addEventListener("click", () => {
      state.answered = button.dataset.answer;
      state.showAnswer = true;
      render();
    });
  });
  document.querySelector("[data-show-answer]")?.addEventListener("click", () => {
    state.showAnswer = true;
    render();
  });
  document.querySelector("[data-next-card]")?.addEventListener("click", () => {
    const cards = cardsFor(item);
    state.cardIndex = cards.length ? (state.cardIndex + 1) % cards.length : 0;
    state.answered = null;
    state.showAnswer = false;
    localStorage.setItem(progressKey(item.slug), String(state.cardIndex));
    render();
  });
  document.querySelector("[data-reset-cards]")?.addEventListener("click", () => {
    state.cardIndex = 0;
    state.answered = null;
    state.showAnswer = false;
    localStorage.setItem(progressKey(item.slug), "0");
    render();
  });
  document.querySelectorAll("[data-card-kind]").forEach((button) => {
    button.addEventListener("click", () => {
      state.cardKind = button.dataset.cardKind;
      state.cardIndex = 0;
      state.answered = null;
      state.showAnswer = false;
      render();
    });
  });
}

function renderExport(item) {
  return `
    <section class="card-grid">
      <article class="course-card">
        <div>
          <div class="course-code" style="background:${item.color}">MD</div>
          <h4>База знаний</h4>
          <p>Основной markdown-экспорт для чтения и переноса.</p>
        </div>
        ${item.downloads.base ? `<a class="primary-button" href="${item.downloads.base}" download>Скачать</a>` : `<span class="mini-pill">Собрано из vault-папки</span>`}
      </article>
      <article class="course-card">
        <div>
          <div class="course-code" style="background:${item.color}">RAG</div>
          <h4>RAG-версия</h4>
          <p>Линейный формат для поиска, ИИ-помощника и контекстной загрузки.</p>
        </div>
        ${item.downloads.rag ? `<a class="primary-button" href="${item.downloads.rag}" download>Скачать</a>` : `<span class="empty">Нет файла</span>`}
      </article>
      <article class="course-card">
        <div>
          <div class="course-code" style="background:${item.color}">JSON</div>
          <h4>Данные webapp</h4>
          <p>Read-only snapshot: разделы, карточки, ссылки на источники.</p>
        </div>
        <a class="primary-button" href="data/content.json" download>Скачать</a>
      </article>
    </section>
  `;
}

function render() {
  if (!state.data) return;
  if (state.query.trim()) {
    renderHome();
    return;
  }
  if (!state.discipline || state.tab === "home") {
    renderHome();
  } else {
    renderDiscipline();
  }
}

async function boot() {
  const response = await fetch("data/content.json", { cache: "no-store" });
  state.data = await response.json();
  parseHash();
  if (state.discipline) {
    state.cardIndex = Number(localStorage.getItem(progressKey(state.discipline)) || 0);
  }
  render();
  window.addEventListener("hashchange", () => {
    parseHash();
    render();
  });
}

boot().catch((error) => {
  app.innerHTML = `<div class="loading">Не удалось загрузить webapp: ${escapeHtml(error.message)}</div>`;
});
