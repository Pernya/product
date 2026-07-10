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
  section: null,
  query: "",
  cardQuery: "",
  cardIndex: 0,
  answered: null,
  showAnswer: false,
  cardKind: "all",
  cardStatus: "all",
  cardDifficulty: "all",
  cardSort: "topic",
  coverageFilter: "all",
  briefHidden: localStorage.getItem("ucp-miniapp-reader-brief") === "hidden",
};

const progressKey = (slug) => `ucp-miniapp-progress:${slug}`;
const solvedKey = (slug) => `ucp-miniapp-solved:${slug}`;
const sectionDoneKey = (slug) => `ucp-miniapp-sections:${slug}`;
const reviewKey = (slug) => `ucp-miniapp-review:${slug}`;
const activityKey = "ucp-miniapp-activity";
const dayMs = 24 * 60 * 60 * 1000;
const reviewIntervals = [1, 3, 7, 14, 30, 60];

function dateKey(date = new Date()) {
  const local = new Date(date.getFullYear(), date.getMonth(), date.getDate());
  return local.toISOString().slice(0, 10);
}

function addDaysKey(days, from = new Date()) {
  return dateKey(new Date(from.getFullYear(), from.getMonth(), from.getDate() + days));
}

function readStoredObject(key) {
  try {
    const value = JSON.parse(localStorage.getItem(key) || "{}");
    return value && typeof value === "object" && !Array.isArray(value) ? value : {};
  } catch {
    return {};
  }
}

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function pluralRu(count, one, few, many) {
  const mod10 = Math.abs(count) % 10;
  const mod100 = Math.abs(count) % 100;
  if (mod10 === 1 && mod100 !== 11) return one;
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return few;
  return many;
}

function inlineMd(value) {
  let text = escapeHtml(value);
  text = text.replace(/\[\[([^\]|]+)\|([^\]]+)\]\]/g, "$2");
  text = text.replace(/\[\[([^\]]+)\]\]/g, "$1");
  text = text.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  text = text.replace(/`([^`]+)`/g, "<code>$1</code>");
  text = text.replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g, '<a href="$2" target="_blank" rel="noreferrer">$1</a>');
  return text;
}

function stripPlantUmlBlocks(markdown) {
  return String(markdown || "")
    .replace(/```(?:plantuml|puml)\s*[\s\S]*?```/gi, "")
    .replace(/@startuml[\s\S]*?@enduml/gi, "");
}

function renderMarkdown(markdown) {
  const lines = stripPlantUmlBlocks(markdown).split(/\r?\n/);
  const out = [];
  let list = null;
  let table = [];

  const closeList = () => {
    if (!list) return;
    out.push(`</${list}>`);
    list = null;
  };

  const closeTable = () => {
    if (!table.length) return;
    const rows = table.filter((row) => !/^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$/.test(row));
    if (rows.length) {
      out.push("<div class=\"table-scroll\"><table>");
      rows.forEach((row, index) => {
        const cells = row.replace(/^\||\|$/g, "").split("|").map((cell) => cell.trim());
        const tag = index === 0 ? "th" : "td";
        out.push(`<tr>${cells.map((cell) => `<${tag}>${inlineMd(cell)}</${tag}>`).join("")}</tr>`);
      });
      out.push("</table></div>");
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
    const heading = line.match(/^(#{2,5})\s+(.+)$/);
    if (heading) {
      closeList();
      const level = Math.min(4, Math.max(3, heading[1].length));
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

function providerOf(item) {
  const path = item.course_dir || item.source_path || "";
  if (path.includes("/Бауманка/")) return "Бауманка";
  if (path.includes("/ВШЭ/")) return "ВШЭ";
  return "UCP";
}

function groupedDisciplines(items = state.data.disciplines) {
  const groups = new Map();
  for (const item of items) {
    const provider = providerOf(item);
    if (!groups.has(provider)) groups.set(provider, []);
    groups.get(provider).push(item);
  }
  return [...groups.entries()].map(([provider, disciplines]) => ({ provider, disciplines }));
}

function totals() {
  const disciplines = state.data.disciplines;
  return {
    disciplines: disciplines.length,
    sections: disciplines.reduce((sum, item) => sum + item.stats.sections, 0),
    cards: disciplines.reduce((sum, item) => sum + item.stats.cards, 0),
  };
}

function sectionDoneIds(item) {
  try {
    const ids = JSON.parse(localStorage.getItem(sectionDoneKey(item.slug)) || "[]");
    return new Set(Array.isArray(ids) ? ids : []);
  } catch {
    return new Set();
  }
}

function setSectionDone(item, sectionId, done) {
  const ids = sectionDoneIds(item);
  if (done) ids.add(sectionId);
  else ids.delete(sectionId);
  localStorage.setItem(sectionDoneKey(item.slug), JSON.stringify([...ids]));
  if (done) recordStudyActivity();
}

function reviewState(item) {
  return readStoredObject(reviewKey(item.slug));
}

function writeReviewState(item, records) {
  localStorage.setItem(reviewKey(item.slug), JSON.stringify(records));
}

function isCardDue(item, card) {
  const record = reviewState(item)[card.id];
  return Boolean(record) && String(record.due || "") <= dateKey();
}

function dueCardsFor(item) {
  return [...(item.cards || [])].filter((card) => isCardDue(item, card));
}

function scheduleCardReview(item, cardId, remembered) {
  const records = reviewState(item);
  if (!remembered) {
    records[cardId] = { level: 0, due: dateKey(), last: dateKey() };
  } else {
    const previous = records[cardId] || {};
    const level = Math.min(Number(previous.level || 0) + 1, reviewIntervals.length);
    const interval = reviewIntervals[Math.max(0, level - 1)] || reviewIntervals[reviewIntervals.length - 1];
    records[cardId] = { level, due: addDaysKey(interval), last: dateKey() };
  }
  writeReviewState(item, records);
  recordStudyActivity();
}

function clearCardReview(item, cardId) {
  const records = reviewState(item);
  delete records[cardId];
  writeReviewState(item, records);
}

function recordStudyActivity() {
  const activity = readStoredObject(activityKey);
  const today = dateKey();
  activity[today] = Number(activity[today] || 0) + 1;
  localStorage.setItem(activityKey, JSON.stringify(activity));
}

function streakInfo() {
  const activity = readStoredObject(activityKey);
  const today = dateKey();
  let cursor = activity[today] ? new Date() : new Date(Date.now() - dayMs);
  let streak = 0;
  for (;;) {
    const key = dateKey(cursor);
    if (!activity[key]) break;
    streak += 1;
    cursor = new Date(cursor.getTime() - dayMs);
  }
  return { streak, today: Number(activity[today] || 0) };
}

function learningSummary() {
  const due = state.data.disciplines.reduce((sum, item) => sum + dueCardsFor(item).length, 0);
  const streak = streakInfo();
  return { due, streak: streak.streak, today: streak.today };
}

function coverageStatus(item) {
  if (!item.stats.sections) return { key: "empty", label: "Пусто", tone: "bad" };
  if (!item.stats.cards) return { key: "needs-cards", label: "Нужны карточки", tone: "warn" };
  if (item.stats.cards < item.stats.sections * 3) return { key: "thin", label: "Мало вопросов", tone: "warn" };
  return { key: "ready", label: "Готово", tone: "ok" };
}

function coverageSummary(items = state.data.disciplines) {
  return items.reduce((summary, item) => {
    const status = coverageStatus(item).key;
    summary[status] = (summary[status] || 0) + 1;
    return summary;
  }, { ready: 0, "needs-cards": 0, thin: 0, empty: 0 });
}

function filterByCoverage(items) {
  if (state.coverageFilter === "all") return items;
  return items.filter((item) => coverageStatus(item).key === state.coverageFilter);
}

function nextReviewTarget() {
  for (const item of state.data.disciplines) {
    const card = dueCardsFor(item)[0];
    if (card) return { item, card };
  }
  return null;
}

function courseProgress(item) {
  const sections = item.document.sections || [];
  const doneSections = sectionDoneIds(item);
  const solved = solvedCardIds(item);
  const readDone = sections.filter((section) => doneSections.has(section.id)).length;
  const solvedCards = (item.cards || []).filter((card) => solved.has(card.id)).length;
  const readPercent = sections.length ? readDone / sections.length : null;
  const cardPercent = (item.cards || []).length ? solvedCards / (item.cards || []).length : null;
  const progressParts = [readPercent, cardPercent].filter((value) => value !== null);
  const percent = progressParts.length
    ? Math.round((progressParts.reduce((sum, value) => sum + value, 0) / progressParts.length) * 100)
    : 0;
  return {
    percent,
    readDone,
    sections: sections.length,
    solvedCards,
    cards: (item.cards || []).length,
    nextSection: sections.find((section) => !doneSections.has(section.id)) || sections[0] || null,
  };
}

function courseModuleSize(sectionCount) {
  if (sectionCount > 48) return 8;
  if (sectionCount > 24) return 6;
  return 4;
}

function courseModules(item) {
  const sections = item.document.sections || [];
  const done = sectionDoneIds(item);
  const size = courseModuleSize(sections.length);
  const modules = [];
  for (let index = 0; index < sections.length; index += size) {
    const moduleSections = sections.slice(index, index + size);
    const doneCount = moduleSections.filter((section) => done.has(section.id)).length;
    const nextSection = moduleSections.find((section) => !done.has(section.id)) || moduleSections[0];
    const kinds = moduleSections.reduce((acc, section) => {
      const kind = lessonKind(section);
      acc[kind] = (acc[kind] || 0) + 1;
      return acc;
    }, {});
    modules.push({
      id: `m${modules.length + 1}`,
      number: modules.length + 1,
      title: `Модуль ${modules.length + 1}`,
      sections: moduleSections,
      doneCount,
      nextSection,
      percent: moduleSections.length ? Math.round((doneCount / moduleSections.length) * 100) : 0,
      kind: Object.entries(kinds).sort((a, b) => b[1] - a[1])[0]?.[0] || "Материал",
    });
  }
  return modules;
}

function courseLoadLabel(sectionCount) {
  if (sectionCount > 30) return "Длинный курс";
  if (sectionCount > 14) return "Средний курс";
  return "Короткий курс";
}

function nextStudyTarget() {
  return state.data.disciplines
    .map((item) => ({ item, progress: courseProgress(item) }))
    .find(({ progress }) => progress.nextSection && progress.percent < 100)
    || null;
}

function currentDiscipline() {
  return state.data.disciplines.find((item) => item.slug === state.discipline) || null;
}

function parseRoute() {
  const parts = location.hash.replace(/^#\/?/, "").split("/").filter(Boolean).map(decodeURIComponent);
  if (parts[0] !== "d") {
    state.discipline = null;
    state.tab = "home";
    state.section = null;
    return;
  }
  state.discipline = parts[1] || state.data.disciplines[0]?.slug || null;
  state.tab = parts[2] === "bank" ? "bank" : "read";
  state.section = parts[3] || null;
}

function navigate(slug = null, tab = "read", section = null) {
  const previousDiscipline = state.discipline;
  const hash = slug
    ? `#/d/${encodeURIComponent(slug)}/${tab}${section ? `/${encodeURIComponent(section)}` : ""}`
    : "#/";
  history.pushState(null, "", hash);
  parseRoute();
  if (slug) {
    state.cardIndex = Number(localStorage.getItem(progressKey(slug)) || 0);
    if (slug !== previousDiscipline) {
      state.cardQuery = "";
      state.cardKind = "all";
      state.cardStatus = "all";
      state.cardDifficulty = "all";
      state.cardSort = "topic";
    }
  }
  state.answered = null;
  state.showAnswer = false;
  render();
  if (!section) requestAnimationFrame(() => window.scrollTo(0, 0));
}

function scrollToSection(sectionId, behavior = "smooth") {
  if (!sectionId) return;
  requestAnimationFrame(() => {
    const target = document.getElementById(sectionId);
    if (!target) return;
    target.open = true;
    target.scrollIntoView({ behavior, block: "start" });
  });
}

function lessonKind(section) {
  const hay = `${section.title} ${section.summary || ""}`.toLowerCase();
  if (/тест|экзам|вопрос|quiz|q&a/.test(hay)) return "Контроль";
  if (/практи|задач|кейс|домаш|дз|project/.test(hay)) return "Практика";
  if (/глоссар|справочник|формул|метрик/.test(hay)) return "Справочник";
  return "Материал";
}

function lessonEta(section) {
  const chars = String(section.plain || section.markdown || "").length;
  return Math.max(4, Math.min(45, Math.round(chars / 1100) * 5 || 5));
}

function shell(inner) {
  const total = totals();
  const groups = groupedDisciplines();
  app.innerHTML = `
    <div class="app-layout">
      <header class="app-header">
        <button class="wordmark" type="button" data-home>UCP Atlas</button>
        <div class="header-counts" aria-label="Сводка">
          <span><strong>${total.disciplines}</strong> дисциплин</span>
          <span><strong>${total.sections}</strong> тем</span>
          <span><strong>${total.cards}</strong> вопросов</span>
        </div>
      </header>
      <aside class="course-sidebar">
        <label class="sidebar-search">
          <span>Поиск</span>
          <input id="globalSearch" value="${escapeHtml(state.query)}" placeholder="Курс, тема, вопрос" autocomplete="off">
        </label>
        <nav class="sidebar-courses" aria-label="Дисциплины">
          ${groups.map((group) => `
            <section class="sidebar-group">
              <h2>${escapeHtml(group.provider)}</h2>
              ${group.disciplines.map((item) => `
                <button class="sidebar-course ${item.slug === state.discipline ? "active" : ""}" type="button" data-open="${item.slug}">
                  <span>${escapeHtml(item.title)}</span>
                  <small>${courseProgress(item).percent}% · ${item.stats.sections} · ${item.stats.cards}</small>
                </button>
              `).join("")}
            </section>
          `).join("")}
        </nav>
      </aside>
      <main class="app-main">${inner}</main>
    </div>
  `;
  bindShell();
}

function bindShell() {
  document.querySelectorAll("[data-home]").forEach((button) => {
    button.addEventListener("click", () => {
      state.query = "";
      navigate();
    });
  });

  document.querySelectorAll(".sidebar-course[data-open]").forEach((button) => {
    button.addEventListener("click", () => {
      state.query = "";
      navigate(button.dataset.open, "read");
    });
  });

  const input = document.querySelector("#globalSearch");
  input?.addEventListener("input", (event) => {
    state.query = event.target.value;
    state.discipline = null;
    state.tab = "home";
    history.replaceState(null, "", "#/");
    render();
    requestAnimationFrame(() => {
      const nextInput = document.querySelector("#globalSearch");
      nextInput?.focus();
      nextInput?.setSelectionRange(state.query.length, state.query.length);
    });
  });
}

function renderHome() {
  const query = state.query.trim().toLowerCase();
  if (query) {
    shell(renderSearchResults(query));
    bindHome();
    return;
  }

  const filteredItems = filterByCoverage(state.data.disciplines);
  const groups = groupedDisciplines(filteredItems);
  const reviewTarget = nextReviewTarget();
  const next = reviewTarget ? null : nextStudyTarget();
  const learning = learningSummary();
  const coverage = coverageSummary();
  shell(`
    <section class="page">
      <header class="page-heading">
        <div>
          <p class="eyebrow">База знаний</p>
          <h1>Все дисциплины</h1>
        </div>
        <strong class="large-count">${state.data.disciplines.length}</strong>
      </header>
      <section class="home-console">
        ${reviewTarget ? `
          <button class="next-step review" type="button" data-open="${reviewTarget.item.slug}" data-card-id="${reviewTarget.card.id}" data-review="true">
            <span>Повторить</span>
            <strong>${escapeHtml(reviewTarget.item.title)}</strong>
            <small>${escapeHtml(cardQuestion(reviewTarget.card))}</small>
          </button>
        ` : next ? `
          <button class="next-step" type="button" data-open="${next.item.slug}" data-section="${next.progress.nextSection.id}">
            <span>Продолжить</span>
            <strong>${escapeHtml(next.item.title)}</strong>
            <small>${escapeHtml(next.progress.nextSection.title)}</small>
          </button>
        ` : `
          <div class="next-step is-static">
            <span>Прогресс</span>
            <strong>Все темы закрыты</strong>
            <small>Перейдите в тренажёр для повторения.</small>
          </div>
        `}
        <div class="home-stats">
          <span><strong>${learning.due}</strong> сегодня</span>
          <span><strong>${learning.streak}</strong> ${pluralRu(learning.streak, "день", "дня", "дней")}</span>
          <span><strong>${learning.today}</strong> сделано</span>
          <span><strong>${coverage["needs-cards"]}</strong> требуют</span>
        </div>
      </section>
      <nav class="coverage-filters" aria-label="Покрытие дисциплин">
        <button class="${state.coverageFilter === "all" ? "active" : ""}" type="button" data-coverage="all">
          Все <span>${state.data.disciplines.length}</span>
        </button>
        <button class="${state.coverageFilter === "ready" ? "active" : ""}" type="button" data-coverage="ready">
          Готово <span>${coverage.ready}</span>
        </button>
        <button class="${state.coverageFilter === "needs-cards" ? "active" : ""}" type="button" data-coverage="needs-cards">
          Нужны карточки <span>${coverage["needs-cards"]}</span>
        </button>
        <button class="${state.coverageFilter === "thin" ? "active" : ""}" type="button" data-coverage="thin">
          Мало вопросов <span>${coverage.thin}</span>
        </button>
      </nav>
      <div class="course-list">
        <div class="course-list-head" aria-hidden="true">
          <span>Дисциплина</span>
          <span>Статус</span>
          <span>Прогресс</span>
          <span>Темы</span>
          <span>Вопросы</span>
        </div>
        ${groups.length ? groups.map((group) => `
          <section class="course-group">
            <h2>${escapeHtml(group.provider)}</h2>
            ${group.disciplines.map((item) => {
              const progress = courseProgress(item);
              const status = coverageStatus(item);
              return `
                <button class="course-list-row" type="button" data-open="${item.slug}">
                  <span>
                    <strong>${escapeHtml(item.title)}</strong>
                    <small>${escapeHtml(item.description)}</small>
                  </span>
                  <span class="coverage-badge ${status.tone}">${escapeHtml(status.label)}</span>
                  <span class="course-progress-cell">
                    <i><b style="width:${progress.percent}%"></b></i>
                    <em>${progress.percent}%</em>
                  </span>
                  <b>${item.stats.sections}</b>
                  <b>${item.stats.cards}</b>
                </button>
              `;
            }).join("")}
          </section>
        `).join("") : `<div class="empty-state">Нет дисциплин в этом статусе</div>`}
      </div>
    </section>
  `);
  bindHome();
}

function bindHome() {
  document.querySelectorAll("[data-coverage]").forEach((button) => {
    button.addEventListener("click", () => {
      state.coverageFilter = button.dataset.coverage;
      render();
    });
  });

  document.querySelectorAll(".course-list-row[data-open], .search-row[data-open], .next-step[data-open]").forEach((button) => {
    button.addEventListener("click", () => {
      const reviewMode = button.dataset.review === "true";
      const tab = button.dataset.cardId || reviewMode ? "bank" : "read";
      navigate(button.dataset.open, tab, button.dataset.section || null);
      if (button.dataset.cardId) {
        const item = currentDiscipline();
        state.cardKind = "all";
        state.cardStatus = reviewMode ? "due" : "all";
        state.cardDifficulty = "all";
        state.cardSort = "topic";
        const index = cardsFor(item).findIndex((card) => card.id === button.dataset.cardId);
        state.cardIndex = Math.max(0, index);
        render();
      }
    });
  });
}

function renderSearchResults(query) {
  const hits = [];
  for (const item of state.data.disciplines) {
    if (`${item.title} ${item.description}`.toLowerCase().includes(query)) {
      hits.push({ item, type: "Дисциплина", title: item.title, detail: providerOf(item) });
    }
    for (const section of item.document.sections) {
      if (`${section.title} ${section.summary} ${section.plain}`.toLowerCase().includes(query)) {
        hits.push({ item, section, type: "Тема", title: section.title, detail: item.title });
      }
      if (hits.length >= 40) break;
    }
    for (const card of item.cards || []) {
      if (`${card.term} ${card.answer} ${card.topic}`.toLowerCase().includes(query)) {
        hits.push({ item, card, type: "Вопрос", title: cardQuestion(card), detail: `${item.title} · ${cardSectionLabel(card)}` });
      }
      if (hits.length >= 40) break;
    }
    if (hits.length >= 40) break;
  }

  return `
    <section class="page">
      <header class="page-heading">
        <div>
          <p class="eyebrow">Поиск</p>
          <h1>${escapeHtml(state.query)}</h1>
        </div>
        <strong class="large-count">${hits.length}</strong>
      </header>
      <div class="search-list">
        ${hits.length ? hits.map((hit) => `
          <button class="search-row" type="button" data-open="${hit.item.slug}" ${hit.section ? `data-section="${hit.section.id}"` : ""} ${hit.card ? `data-card-id="${hit.card.id}"` : ""}>
            <span>${escapeHtml(hit.type)}</span>
            <strong>${escapeHtml(hit.title)}</strong>
            <small>${escapeHtml(hit.detail)}</small>
          </button>
        `).join("") : `<div class="empty-state">Ничего не найдено</div>`}
      </div>
    </section>
  `;
}

function renderDiscipline() {
  const item = currentDiscipline();
  if (!item) {
    navigate();
    return;
  }
  const progress = courseProgress(item);
  const dueCount = dueCardsFor(item).length;
  const coverage = coverageStatus(item);
  const modules = courseModules(item);

  shell(`
    <section class="page course-page" style="--course-accent:${item.color}">
      <header class="course-heading">
        <div class="course-copy">
          <button class="breadcrumb" type="button" data-home>Все дисциплины</button>
          <div class="course-statusline">
            <p class="eyebrow">${escapeHtml(providerOf(item))}</p>
            <span class="coverage-badge ${coverage.tone}">${escapeHtml(coverage.label)}</span>
            <span>${escapeHtml(courseLoadLabel(progress.sections))}</span>
          </div>
          <h1>${escapeHtml(item.title)}</h1>
          <p class="course-description">${escapeHtml(item.description)}</p>
          <div class="course-meta-strip" aria-label="Параметры дисциплины">
            <span><b>${modules.length}</b><em>модулей</em></span>
            <span><b>${progress.sections}</b><em>тем</em></span>
            <span><b>${progress.cards}</b><em>вопросов</em></span>
            <span><b>${dueCount}</b><em>сегодня</em></span>
          </div>
        </div>
        <aside class="course-overview">
          <div class="course-percent">${progress.percent}<span>%</span></div>
          <div class="course-meter" aria-label="Прогресс ${progress.percent}%">
            <i style="width:${progress.percent}%"></i>
          </div>
          <p class="course-next">
            <span>Следующий шаг</span>
            <strong>${progress.nextSection ? escapeHtml(progress.nextSection.title) : "Повторение карточек"}</strong>
          </p>
          <dl class="course-totals">
            <div><dt>Темы</dt><dd>${progress.readDone}/${progress.sections}</dd></div>
            <div><dt>Вопросы</dt><dd>${progress.solvedCards}/${progress.cards}</dd></div>
            <div><dt>Модули</dt><dd>${modules.length}</dd></div>
            <div><dt>Сегодня</dt><dd>${dueCount}</dd></div>
          </dl>
          ${progress.nextSection ? `
            <button class="continue-button" type="button" data-continue-section="${progress.nextSection.id}">
              Продолжить
            </button>
          ` : ""}
        </aside>
      </header>
      <nav class="course-tabs" aria-label="Разделы дисциплины">
        <button class="${state.tab === "read" ? "active" : ""}" type="button" data-tab="read">Материалы</button>
        <button class="${state.tab === "bank" ? "active" : ""}" type="button" data-tab="bank">
          Тренажёр <span>${item.stats.cards}</span>
        </button>
      </nav>
      ${state.tab === "bank" ? renderBank(item) : `${renderCoursePath(item)}${renderRead(item)}`}
    </section>
  `);

  document.querySelectorAll("[data-tab]").forEach((button) => {
    button.addEventListener("click", () => navigate(item.slug, button.dataset.tab));
  });
  document.querySelector("[data-continue-section]")?.addEventListener("click", (event) => {
    navigate(item.slug, "read", event.currentTarget.dataset.continueSection);
  });
  bindReader(item);
  bindCards(item);
  if (state.section) scrollToSection(state.section, "auto");
}

function renderCoursePath(item) {
  const modules = courseModules(item);
  const progress = courseProgress(item);
  const activeSection = item.document.sections.find((section) => section.id === state.section) || progress.nextSection;
  if (!modules.length) return "";
  return `
    <section class="course-path" aria-label="Маршрут курса">
      <header>
        <div>
          <p class="eyebrow">Маршрут</p>
          <h2>${activeSection ? escapeHtml(activeSection.title) : "Все темы закрыты"}</h2>
        </div>
        <span>${progress.readDone}/${progress.sections}</span>
      </header>
      <div class="module-track">
        ${modules.map((module) => {
          const isDone = module.percent === 100;
          const isActive = module.sections.some((section) => section.id === activeSection?.id);
          return `
            <button class="module-step ${isDone ? "done" : ""} ${isActive ? "active" : ""}" type="button" data-section="${module.nextSection?.id || ""}">
              <span>${module.number}</span>
              <strong>${module.title}</strong>
              <small>${module.kind} · ${module.doneCount}/${module.sections.length}</small>
              <i><b style="width:${module.percent}%"></b></i>
            </button>
          `;
        }).join("")}
      </div>
    </section>
  `;
}

function renderRead(item) {
  const sections = item.document.sections;
  const done = sectionDoneIds(item);
  const progress = courseProgress(item);
  const coverage = coverageStatus(item);
  return `
    <div class="reader-layout ${state.briefHidden ? "brief-hidden" : ""}">
      <aside class="outline-panel">
        <h2>Содержание</h2>
        <nav>
          ${sections.map((section) => `
            <button class="${done.has(section.id) ? "done" : ""} ${state.section === section.id ? "active" : ""}" type="button" data-section="${section.id}">
              <span>${done.has(section.id) ? "✓" : section.number}</span>
              <strong>${escapeHtml(section.title)}</strong>
            </button>
          `).join("")}
        </nav>
      </aside>
      <main class="lesson-list">
        ${state.briefHidden ? `<button class="show-brief" type="button" data-brief="show">Показать бриф</button>` : ""}
        ${item.document.intro ? `
          <details class="lesson" open>
            <summary>
              <span>00</span>
              <div><h2>Контекст курса</h2><p>Вводный материал</p></div>
            </summary>
            <div class="lesson-content">${renderMarkdown(item.document.intro)}</div>
          </details>
        ` : ""}
        ${sections.map((section, index) => `
          <details class="lesson ${done.has(section.id) ? "done" : ""}" id="${section.id}" ${index < 2 || state.section === section.id ? "open" : ""}>
            <summary>
              <span>${section.number}</span>
              <div>
                <h2>${escapeHtml(section.title)}</h2>
                <p>${escapeHtml(lessonKind(section))} · ${lessonEta(section)} мин</p>
              </div>
            </summary>
            <div class="lesson-content">${renderMarkdown(section.markdown)}</div>
            <footer class="lesson-actions">
              <span>${done.has(section.id) ? "Пройдено" : "Не отмечено"}</span>
              <button class="${done.has(section.id) ? "active" : ""}" type="button" data-toggle-section="${section.id}">
                ${done.has(section.id) ? "Снять отметку" : "Отметить тему"}
              </button>
            </footer>
          </details>
        `).join("")}
      </main>
      ${state.briefHidden ? "" : `
        <aside class="brief-panel">
          <header>
            <h2>Бриф</h2>
            <button type="button" data-brief="hide">Скрыть</button>
          </header>
          <p>${progress.nextSection ? `Дальше: ${escapeHtml(progress.nextSection.title)}` : "Темы закрыты. Повторяйте вопросы."}</p>
          <dl>
            <div><dt>Прогресс</dt><dd>${progress.percent}%</dd></div>
            <div><dt>Статус</dt><dd>${escapeHtml(coverage.label)}</dd></div>
            <div><dt>Темы</dt><dd>${progress.readDone}/${progress.sections}</dd></div>
            <div><dt>Сегодня</dt><dd>${dueCardsFor(item).length}</dd></div>
            <div><dt>Термины</dt><dd>${item.stats.term_cards}</dd></div>
            <div><dt>Экзамен</dt><dd>${item.stats.exam_cards}</dd></div>
          </dl>
        </aside>
      `}
    </div>
  `;
}

function bindReader(item) {
  if (state.tab !== "read") return;
  document.querySelectorAll("[data-section]").forEach((button) => {
    button.addEventListener("click", () => {
      const section = button.dataset.section;
      history.replaceState(null, "", `#/d/${encodeURIComponent(item.slug)}/read/${encodeURIComponent(section)}`);
      state.section = section;
      render();
      scrollToSection(section);
    });
  });
  document.querySelectorAll("[data-brief]").forEach((button) => {
    button.addEventListener("click", () => {
      const scrollTop = window.scrollY;
      state.briefHidden = button.dataset.brief === "hide";
      localStorage.setItem("ucp-miniapp-reader-brief", state.briefHidden ? "hidden" : "visible");
      render();
      requestAnimationFrame(() => window.scrollTo(0, scrollTop));
    });
  });
  document.querySelectorAll("[data-toggle-section]").forEach((button) => {
    button.addEventListener("click", () => {
      const scrollTop = window.scrollY;
      const sectionId = button.dataset.toggleSection;
      setSectionDone(item, sectionId, !sectionDoneIds(item).has(sectionId));
      render();
      requestAnimationFrame(() => window.scrollTo(0, scrollTop));
    });
  });
}

function cardKindLabel(card) {
  if (card.kind === "term") return "Термин";
  if (card.kind === "exam") return "Экзамен";
  return "Задача";
}

function cardDifficulty(card) {
  if (card.kind === "term") return "easy";
  if (String(card.answer || "").length > 700) return "hard";
  return "medium";
}

function difficultyLabel(level) {
  if (level === "easy") return "Легко";
  if (level === "hard") return "Сложно";
  return "Средне";
}

function cardSectionLabel(card) {
  return String(card.section_title || card.topic || "Без темы")
    .replace(/^95\s+(Экзамен|Термины)\s*[-–]\s*/i, "")
    .replace(/\s+UCP\s+test\s+bank$/i, "")
    .trim() || "Без темы";
}

function cardQuestion(card) {
  const explicit = String(card.question || "").trim();
  if (explicit) return explicit;
  const term = String(card.term || "").trim();
  if (!term) return "Выберите правильный ответ";
  if (/[?？]$/.test(term)) return term;
  if (card.kind === "term") return `Что означает «${term}»?`;
  if (/\s(?:и|&)\s/i.test(term)) return `Что означают «${term}»?`;
  return `Объясните понятие «${term}»`;
}

function solvedCardIds(item) {
  try {
    const ids = JSON.parse(localStorage.getItem(solvedKey(item.slug)) || "[]");
    return new Set(Array.isArray(ids) ? ids : []);
  } catch {
    return new Set();
  }
}

function setCardSolved(item, cardId, solved) {
  const ids = solvedCardIds(item);
  if (solved) ids.add(cardId);
  else ids.delete(cardId);
  localStorage.setItem(solvedKey(item.slug), JSON.stringify([...ids]));
  if (!solved) clearCardReview(item, cardId);
}

function cardsFor(item) {
  let cards = [...(item.cards || [])];
  if (state.cardKind !== "all") cards = cards.filter((card) => card.kind === state.cardKind);
  if (state.cardDifficulty !== "all") cards = cards.filter((card) => cardDifficulty(card) === state.cardDifficulty);
  if (state.cardStatus !== "all") {
    const solved = solvedCardIds(item);
    cards = cards.filter((card) => {
      if (state.cardStatus === "solved") return solved.has(card.id);
      if (state.cardStatus === "due") return isCardDue(item, card);
      return !solved.has(card.id);
    });
  }
  const query = state.cardQuery.trim().toLowerCase();
  if (query) {
    cards = cards.filter((card) => `${cardQuestion(card)} ${card.term} ${card.topic} ${card.answer}`.toLowerCase().includes(query));
  }
  if (state.cardSort === "title") {
    cards.sort((a, b) => cardQuestion(a).localeCompare(cardQuestion(b), "ru"));
  } else if (state.cardSort === "difficulty") {
    const rank = { easy: 0, medium: 1, hard: 2 };
    cards.sort((a, b) => rank[cardDifficulty(a)] - rank[cardDifficulty(b)] || cardQuestion(a).localeCompare(cardQuestion(b), "ru"));
  } else {
    cards.sort((a, b) => cardSectionLabel(a).localeCompare(cardSectionLabel(b), "ru") || cardQuestion(a).localeCompare(cardQuestion(b), "ru"));
  }
  return cards;
}

function renderBank(item) {
  const cards = cardsFor(item);
  const solved = solvedCardIds(item);
  const index = cards.length ? Math.max(0, Math.min(state.cardIndex, cards.length - 1)) : 0;
  const card = cards[index];
  const solvedVisible = cards.filter((problem) => solved.has(problem.id)).length;
  const dueCount = dueCardsFor(item).length;

  return `
    <section class="bank">
      <header class="bank-toolbar">
        <h2>Тренажёр <span>${cards.length}</span></h2>
        <label class="bank-search">
          <span>Поиск</span>
          <input value="${escapeHtml(state.cardQuery)}" data-card-query placeholder="Вопрос или тема">
        </label>
        <label>
          <span>Тип</span>
          <select data-card-kind>
            <option value="all" ${state.cardKind === "all" ? "selected" : ""}>Все</option>
            <option value="term" ${state.cardKind === "term" ? "selected" : ""}>Термины</option>
            <option value="exam" ${state.cardKind === "exam" ? "selected" : ""}>Экзамен</option>
          </select>
        </label>
        <label>
          <span>Сложность</span>
          <select data-card-difficulty>
            <option value="all" ${state.cardDifficulty === "all" ? "selected" : ""}>Все</option>
            <option value="easy" ${state.cardDifficulty === "easy" ? "selected" : ""}>Легко</option>
            <option value="medium" ${state.cardDifficulty === "medium" ? "selected" : ""}>Средне</option>
            <option value="hard" ${state.cardDifficulty === "hard" ? "selected" : ""}>Сложно</option>
          </select>
        </label>
        <label>
          <span>Статус</span>
          <select data-card-status>
            <option value="all" ${state.cardStatus === "all" ? "selected" : ""}>Все</option>
            <option value="due" ${state.cardStatus === "due" ? "selected" : ""}>Сегодня</option>
            <option value="unsolved" ${state.cardStatus === "unsolved" ? "selected" : ""}>Не решено</option>
            <option value="solved" ${state.cardStatus === "solved" ? "selected" : ""}>Решено</option>
          </select>
        </label>
        <label class="bank-sort">
          <span>Сортировка</span>
          <select data-card-sort>
            <option value="topic" ${state.cardSort === "topic" ? "selected" : ""}>По теме</option>
            <option value="title" ${state.cardSort === "title" ? "selected" : ""}>По вопросу</option>
            <option value="difficulty" ${state.cardSort === "difficulty" ? "selected" : ""}>По сложности</option>
          </select>
        </label>
      </header>
      ${card ? `
        <div class="bank-progress">
          <i><b style="width:${cards.length ? Math.round((solvedVisible / cards.length) * 100) : 0}%"></b></i>
          <span>${solvedVisible}/${cards.length} · ${dueCount} сегодня</span>
        </div>
        <div class="bank-layout">
          <aside class="problem-list">
            <div class="problem-head">
              <span>#</span><span>Вопрос</span><span>Сложность</span>
            </div>
            ${cards.map((problem, problemIndex) => `
              <button class="problem-row ${problemIndex === index ? "active" : ""}" type="button" data-card-index="${problemIndex}">
                <span class="problem-index ${solved.has(problem.id) ? "solved" : ""}">${solved.has(problem.id) ? "✓" : problemIndex + 1}</span>
                <strong>${escapeHtml(cardQuestion(problem))}</strong>
                <em class="difficulty ${cardDifficulty(problem)}">${escapeHtml(difficultyLabel(cardDifficulty(problem)))}</em>
                <small>${escapeHtml(cardSectionLabel(problem))}</small>
              </button>
            `).join("")}
          </aside>
          <article class="task-panel">
            <header class="task-heading">
              <div>
                <p>${escapeHtml(cardSectionLabel(card))}</p>
                <h2>${escapeHtml(cardQuestion(card))}</h2>
                ${card.section_id ? `<button class="peek-topic" type="button" data-open-card-section="${card.section_id}">Открыть тему</button>` : ""}
              </div>
              <span class="difficulty ${cardDifficulty(card)}">${escapeHtml(difficultyLabel(cardDifficulty(card)))}</span>
            </header>
            ${card.cloze ? `
              <section class="question-context">
                <h3>Заполните пропуск</h3>
                <p>${inlineMd(card.cloze)}</p>
              </section>
            ` : ""}
            ${(card.choices || []).length ? `
              <div class="answer-choices">
                ${card.choices.map((choice) => {
                  const isSelected = state.answered === choice.label;
                  const resultClass = isSelected ? (choice.correct === "true" ? "correct" : "wrong") : "";
                  return `
                    <button class="${resultClass}" type="button" data-answer="${choice.label}">
                      <span>${escapeHtml(choice.label)}</span>
                      <strong>${escapeHtml(choice.answer)}</strong>
                    </button>
                  `;
                }).join("")}
              </div>
            ` : ""}
            <section class="solution ${state.showAnswer || state.answered ? "visible" : ""}">
              <h3>Ответ</h3>
              <p>${inlineMd(card.answer)}</p>
            </section>
            <footer class="task-actions">
              <span>${index + 1} / ${cards.length}</span>
              <div>
                <button type="button" data-prev-card ${index === 0 ? "disabled" : ""}>Назад</button>
                ${(state.showAnswer || state.answered) ? `<button type="button" data-review-again>Не помню</button>` : ""}
                <button class="solved-toggle ${solved.has(card.id) ? "active" : ""}" type="button" data-toggle-solved>
                  ${solved.has(card.id) ? "Помню" : "Помню"}
                </button>
                <button type="button" data-show-answer>Показать ответ</button>
                <button class="primary" type="button" data-next-card ${index === cards.length - 1 ? "disabled" : ""}>Далее</button>
              </div>
            </footer>
          </article>
        </div>
      ` : `
        <section class="empty-bank">
          <h3>${item.stats.cards ? "Нет вопросов" : "Вопросы ещё не собраны"}</h3>
          <p>${item.stats.cards ? "Измените фильтры." : `${item.stats.sections} тем доступны в материалах.`}</p>
          <div>
            ${item.stats.cards ? `<button type="button" data-reset-cards>Сбросить</button>` : ""}
            <button class="primary" type="button" data-open-read>Материалы</button>
          </div>
        </section>
      `}
    </section>
  `;
}

function bindCards(item) {
  if (state.tab !== "bank") return;

  const rerenderAtStart = () => {
    state.cardIndex = 0;
    state.answered = null;
    state.showAnswer = false;
    render();
  };

  document.querySelector("[data-card-query]")?.addEventListener("input", (event) => {
    state.cardQuery = event.target.value;
    rerenderAtStart();
    requestAnimationFrame(() => {
      const input = document.querySelector("[data-card-query]");
      input?.focus();
      input?.setSelectionRange(state.cardQuery.length, state.cardQuery.length);
    });
  });

  document.querySelector("[data-card-kind]")?.addEventListener("change", (event) => {
    state.cardKind = event.target.value;
    rerenderAtStart();
  });

  document.querySelector("[data-card-status]")?.addEventListener("change", (event) => {
    state.cardStatus = event.target.value;
    rerenderAtStart();
  });

  document.querySelector("[data-card-difficulty]")?.addEventListener("change", (event) => {
    state.cardDifficulty = event.target.value;
    rerenderAtStart();
  });

  document.querySelector("[data-card-sort]")?.addEventListener("change", (event) => {
    state.cardSort = event.target.value;
    rerenderAtStart();
  });

  document.querySelector("[data-reset-cards]")?.addEventListener("click", () => {
    state.cardQuery = "";
    state.cardKind = "all";
    state.cardStatus = "all";
    state.cardDifficulty = "all";
    state.cardSort = "topic";
    rerenderAtStart();
  });

  document.querySelector("[data-open-read]")?.addEventListener("click", () => {
    navigate(item.slug, "read");
  });

  document.querySelector("[data-open-card-section]")?.addEventListener("click", (event) => {
    const sectionId = event.currentTarget.dataset.openCardSection;
    navigate(item.slug, "read", sectionId);
    scrollToSection(sectionId);
  });

  document.querySelectorAll("[data-card-index]").forEach((button) => {
    button.addEventListener("click", () => {
      state.cardIndex = Number(button.dataset.cardIndex || 0);
      state.answered = null;
      state.showAnswer = false;
      localStorage.setItem(progressKey(item.slug), String(state.cardIndex));
      render();
    });
  });

  document.querySelectorAll("[data-answer]").forEach((button) => {
    button.addEventListener("click", () => {
      const cards = cardsFor(item);
      const card = cards[Math.max(0, Math.min(state.cardIndex, cards.length - 1))];
      const selectedChoice = (card?.choices || []).find((choice) => choice.label === button.dataset.answer);
      state.answered = button.dataset.answer;
      state.showAnswer = true;
      if (card && selectedChoice?.correct === "true") {
        setCardSolved(item, card.id, true);
        scheduleCardReview(item, card.id, true);
      } else if (card) {
        setCardSolved(item, card.id, false);
        scheduleCardReview(item, card.id, false);
      }
      render();
    });
  });

  document.querySelector("[data-show-answer]")?.addEventListener("click", () => {
    state.showAnswer = true;
    render();
  });

  document.querySelector("[data-toggle-solved]")?.addEventListener("click", () => {
    const cards = cardsFor(item);
    const card = cards[Math.max(0, Math.min(state.cardIndex, cards.length - 1))];
    if (!card) return;
    setCardSolved(item, card.id, true);
    scheduleCardReview(item, card.id, true);
    state.cardIndex = 0;
    state.answered = null;
    state.showAnswer = false;
    render();
  });

  document.querySelector("[data-review-again]")?.addEventListener("click", () => {
    const cards = cardsFor(item);
    const card = cards[Math.max(0, Math.min(state.cardIndex, cards.length - 1))];
    if (!card) return;
    setCardSolved(item, card.id, false);
    scheduleCardReview(item, card.id, false);
    state.cardIndex = 0;
    state.answered = null;
    state.showAnswer = false;
    render();
  });

  document.querySelector("[data-prev-card]")?.addEventListener("click", () => {
    state.cardIndex = Math.max(0, state.cardIndex - 1);
    state.answered = null;
    state.showAnswer = false;
    localStorage.setItem(progressKey(item.slug), String(state.cardIndex));
    render();
  });

  document.querySelector("[data-next-card]")?.addEventListener("click", () => {
    const cards = cardsFor(item);
    state.cardIndex = Math.min(cards.length - 1, state.cardIndex + 1);
    state.answered = null;
    state.showAnswer = false;
    localStorage.setItem(progressKey(item.slug), String(state.cardIndex));
    render();
  });
}

function render() {
  if (!state.data) return;
  if (!state.discipline || state.tab === "home") renderHome();
  else renderDiscipline();
}

async function boot() {
  const response = await fetch("data/content.json", { cache: "no-store" });
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  state.data = await response.json();
  parseRoute();
  if (state.discipline) state.cardIndex = Number(localStorage.getItem(progressKey(state.discipline)) || 0);
  render();
  window.addEventListener("hashchange", () => {
    parseRoute();
    render();
  });
  window.addEventListener("popstate", () => {
    parseRoute();
    render();
  });
}

boot().catch((error) => {
  app.innerHTML = `<div class="loading">Не удалось загрузить webapp: ${escapeHtml(error.message)}</div>`;
});
