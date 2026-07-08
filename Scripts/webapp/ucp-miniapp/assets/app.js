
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
  cardSort: "topic",
  briefHidden: localStorage.getItem("ucp-miniapp-reader-brief") === "hidden",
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

function resetScroll() {
  requestAnimationFrame(() => window.scrollTo(0, 0));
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

function pluralRu(count, one, few, many) {
  const value = Math.abs(Number(count) || 0) % 100;
  const last = value % 10;
  if (value > 10 && value < 20) return many;
  if (last > 1 && last < 5) return few;
  if (last === 1) return one;
  return many;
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
  if (value === "read") return "нужно добить вопросы";
  return "сырой контур";
}

function coveragePercent(item) {
  const sectionWeight = Math.min(52, (item.stats.sections || 0) * 4);
  const cardWeight = Math.min(48, (item.stats.cards || 0) * 0.8);
  return Math.max(6, Math.min(100, Math.round(sectionWeight + cardWeight)));
}

function providerStats(provider, items) {
  return {
    provider,
    courses: items.length,
    sections: items.reduce((sum, item) => sum + item.stats.sections, 0),
    cards: items.reduce((sum, item) => sum + item.stats.cards, 0),
  };
}

function nextActionLabel(item) {
  if ((item.stats.cards || 0) > 0) return "Повторить вопросы";
  if ((item.stats.sections || 0) >= 8) return "Собрать чеклист";
  return "Разобрать raw notes";
}

function reviewLoadLabel(item) {
  const cards = item.stats.cards || 0;
  if (cards >= 200) return "heavy review";
  if (cards >= 50) return "active recall";
  return "read track";
}

function lessonKind(section) {
  const hay = `${section.title} ${section.summary || ""}`.toLowerCase();
  if (/тест|экзам|вопрос|quiz|qa|q&a/.test(hay)) return "quiz";
  if (/практи|задач|кейс|домаш|дз|project/.test(hay)) return "practice";
  if (/глоссар|справочник|формул|метрик/.test(hay)) return "reference";
  return "lesson";
}

function lessonStatus(index) {
  if (index < 2) return "core";
  if (index < 5) return "next";
  return "queue";
}

function lessonEta(section) {
  const chars = String(section.plain || section.markdown || "").length;
  return Math.max(6, Math.min(45, Math.round(chars / 900) * 6 || 8));
}

function scheduleWindow(index) {
  if (index === 0) return "Сегодня";
  if (index === 1) return "Завтра";
  return `Sprint +${index + 1}`;
}

function complianceState(item) {
  if ((item.stats.cards || 0) > 0 && (item.stats.sections || 0) >= 12) return "cert-ready";
  if ((item.stats.sections || 0) >= 8) return "in-progress";
  return "intake";
}

function complianceText(item) {
  const state = complianceState(item);
  if (state === "cert-ready") return "готов к зачёту";
  if (state === "in-progress") return "нужно добить recall";
  return "нужен intake";
}

function masteryBand(item) {
  const pct = coveragePercent(item);
  if (pct >= 90) return "mastery";
  if (pct >= 55) return "progress";
  return "draft";
}

function practiceSignal(item) {
  const title = item.title.toLowerCase();
  if (/аналит|данн|data|метрик/.test(title)) return "метрики + разбор кейса";
  if (/разработ|low|архитект/.test(title)) return "схема + прототип";
  if (/лидер|команд/.test(title)) return "ситуационный разбор";
  return "проектный артефакт";
}

function studyGuideMode(item) {
  if ((item.stats.cards || 0) > 0) return "банк + quiz";
  if ((item.stats.sections || 0) > 20) return "summary + mind map";
  return "study guide";
}

function streakDays(item) {
  return Math.max(2, Math.min(14, Math.round(coveragePercent(item) / 9)));
}

function pacingLabel(item) {
  if ((item.stats.cards || 0) > 0) return "практика";
  if ((item.stats.sections || 0) >= 12) return "самостоятельно";
  return "intake";
}

function moduleState(index) {
  if (index < 2) return "готов";
  if (index < 5) return "следующий";
  return "очередь";
}

function unitLabel(section, index) {
  const kind = lessonKind(section);
  if (kind === "quiz") return "контроль";
  if (kind === "practice") return "практика";
  if (kind === "reference") return "справочник";
  return index < 2 ? "core" : "lesson";
}

function quickNavItems() {
  if (state.discipline) {
    if (state.tab === "bank" || state.tab === "cards") {
      return [];
    }
    return [
      ["overview", "Overview"],
      ["playbook", "Playbook"],
      ["schedule", "Schedule"],
      ["project", "Project"],
      ["material", "Material"],
    ];
  }
  return [
    ["dashboard", "Dashboard"],
    ["learning-os", "Learning OS"],
    ["operations", "Ops"],
    ["mastery", "Mastery"],
    ["courses", "Courses"],
  ];
}

function shell(inner) {
  const disciplines = state.data.disciplines;
  const total = stats();
  const jumpItems = quickNavItems();
  app.innerHTML = `
    <div class="atlas-shell">
      <header class="command-bar">
        <button class="brand-lockup" data-home aria-label="Главная">
          <span class="brand-sigil">U</span>
          <span>
            <strong>UCP Atlas</strong>
            <small>Obsidian learning webapp</small>
          </span>
        </button>
        <label class="command-search">
          <span>search</span>
          <input id="globalSearch" value="${escapeHtml(state.query)}" placeholder="Искать тему, метрику, практику, экзамен…" autocomplete="off">
        </label>
        <div class="command-stats" aria-label="Сводка базы">
          <span><strong>${total.disciplines}</strong> дисциплин</span>
          <span><strong>${total.sections}</strong> разделов</span>
          <span><strong>${total.cards}</strong> вопросов</span>
        </div>
      </header>
      <nav class="course-dock" aria-label="Все дисциплины">
          ${disciplines.map((item) => `
            <button class="dock-pill ${item.slug === state.discipline ? "active" : ""}" data-open="${item.slug}" style="--accent:${item.color}">
              <span>
                <strong>${escapeHtml(item.title)}</strong>
                <small>${escapeHtml(providerOf(item))} · ${item.stats.sections} тем · ${item.stats.cards} вопросов</small>
              </span>
              <i>${coveragePercent(item)}%</i>
            </button>
          `).join("")}
      </nav>
      ${jumpItems.length ? `<nav class="section-jump" aria-label="Быстрая навигация по экрану">
        ${jumpItems.map(([id, label]) => `<button class="jump-link" type="button" data-jump="${id}">${escapeHtml(label)}</button>`).join("")}
      </nav>` : ""}
      <main class="workspace">${inner}</main>
    </div>
  `;
  bindShell();
}

function bindShell() {
  document.querySelector("[data-home]")?.addEventListener("click", () => {
    state.discipline = null;
    state.tab = "home";
    state.query = "";
    state.answered = null;
    state.showAnswer = false;
    setHash();
    render();
    resetScroll();
  });
  document.querySelectorAll("[data-open]").forEach((button) => {
    button.addEventListener("click", () => {
      state.discipline = button.dataset.open;
      state.tab = "read";
      state.query = "";
      state.cardIndex = Number(localStorage.getItem(progressKey(state.discipline)) || 0);
      state.answered = null;
      state.showAnswer = false;
      setHash(state.discipline, "read");
      render();
      resetScroll();
    });
  });
  document.querySelectorAll("[data-jump]").forEach((button) => {
    button.addEventListener("click", () => {
      const target = document.getElementById(button.dataset.jump);
      if (!target) return;
      target.scrollIntoView({ behavior: "smooth", block: "start" });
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
  const groups = groupedDisciplines();
  const sourceStats = groups.map((group) => providerStats(group.provider, group.items));
  shell(`
    <section class="atlas-landing" id="dashboard">
      <div class="landing-copy">
        <div class="kicker">Read-only snapshot · HSE · BMSTU · UCP</div>
        <h1>Учебный атлас</h1>
        <p>Навигационный слой по дисциплинам: темы, практические вопросы и готовность к повторению видны без поиска по папкам.</p>
      </div>
      <aside class="landing-console">
        <div class="console-line"><span>inventory</span><strong>${total.disciplines} courses</strong></div>
        <div class="console-line"><span>content graph</span><strong>${total.sections} sections</strong></div>
        <div class="console-line"><span>практика</span><strong>${total.cards} вопросов</strong></div>
        <button class="primary-button" data-open="${state.data.disciplines[0].slug}">Открыть первый курс</button>
      </aside>
    </section>
    ${state.query ? renderSearchResults() : `
      <section class="atlas-grid">
        <aside class="mission-board">
          <div class="kicker">Операционный срез</div>
          <h2>Что заполнено и где тонко</h2>
          <p>Курсы без банка вопросов остаются в read-контуре. Следующий слой: чеклисты, практикум и экзаменационные вопросы.</p>
          <div class="source-stack">
            ${sourceStats.map((group) => `
              <button class="source-tile">
                <strong>${escapeHtml(group.provider)}</strong>
                <span>${group.courses} курсов · ${group.sections} тем · ${group.cards} вопросов</span>
              </button>
            `).join("")}
          </div>
        </aside>
        <section class="priority-panel">
          <div class="panel-head">
            <div>
              <div class="kicker">Приоритет входа</div>
              <h2>Самые плотные дисциплины</h2>
            </div>
            <span class="status-chip">${focus.length} в фокусе</span>
          </div>
          <div class="priority-list">
            ${focus.map((item, idx) => `
              <article class="priority-row" data-open="${item.slug}" style="--accent:${item.color}">
                <span class="row-rank">${String(idx + 1).padStart(2, "0")}</span>
                <div>
                  <strong>${escapeHtml(item.title)}</strong>
                  <small>${escapeHtml(providerOf(item))} · ${escapeHtml(readinessText(item))}</small>
                </div>
                <span class="row-meter"><i style="width:${coveragePercent(item)}%"></i></span>
              </article>
            `).join("")}
          </div>
        </section>
      </section>
      <section class="learner-dashboard" id="learning-os">
        <article class="planner-card">
          <div>
            <div class="kicker">Учебный dashboard</div>
            <h2>Сегодня</h2>
          </div>
          <div class="planner-grid">
            <div class="planner-metric"><span>Фокус</span><strong>${focus.length}</strong><small>курсов в работе</small></div>
            <div class="planner-metric"><span>Streak</span><strong>${Math.max(...focus.map(streakDays))}d</strong><small>ежедневный темп</small></div>
            <div class="planner-metric"><span>Recall</span><strong>${total.cards}</strong><small>вопросов</small></div>
            <div class="planner-metric"><span>Deadline</span><strong>48h</strong><small>следующий слот</small></div>
          </div>
        </article>
        <article class="path-card">
          <div class="panel-head">
            <div>
              <div class="kicker">Маршрут</div>
              <h2>Следующий правильный шаг</h2>
            </div>
            <span class="status-chip">path + review</span>
          </div>
          <div class="path-thread">
            ${focus.slice(0, 5).map((item, idx) => `
              <button class="path-step" data-open="${item.slug}" style="--accent:${item.color}">
                <i>${String(idx + 1).padStart(2, "0")}</i>
                <span>
                  <strong>${escapeHtml(item.title)}</strong>
                  <small>${escapeHtml(nextActionLabel(item))} · ${escapeHtml(pacingLabel(item))}</small>
                </span>
                <em>${coveragePercent(item)}%</em>
              </button>
            `).join("")}
          </div>
        </article>
        <article class="compliance-card">
          <div class="kicker">Контроль</div>
          <h2>Статусы</h2>
          <div class="compliance-list">
            ${sourceStats.map((group) => `
              <div class="compliance-row">
                <span>
                  <strong>${escapeHtml(group.provider)}</strong>
                  <span>${group.courses} курсов · ${group.sections} тем</span>
                </span>
                <i>${group.cards}</i>
              </div>
            `).join("")}
          </div>
        </article>
      </section>
      <section class="operations-board" id="operations">
        <article class="schedule-board">
          <div class="panel-head">
            <div>
              <div class="kicker">Schedule</div>
              <h2>План прохождения</h2>
            </div>
            <span class="status-chip">self-paced</span>
          </div>
          <div class="deadline-list">
            ${focus.slice(0, 5).map((item, idx) => `
              <button class="deadline-row" data-open="${item.slug}" style="--accent:${item.color}">
                <span>${escapeHtml(scheduleWindow(idx))}</span>
                <strong>${escapeHtml(nextActionLabel(item))}</strong>
                <small>${escapeHtml(item.title)}</small>
                <i>${coveragePercent(item)}%</i>
              </button>
            `).join("")}
          </div>
        </article>
        <article class="matrix-board">
          <div class="panel-head">
            <div>
              <div class="kicker">Training matrix</div>
              <h2>Статусы дисциплин</h2>
            </div>
            <span class="status-chip">compliance</span>
          </div>
          <div class="training-matrix">
            ${sorted.slice(0, 8).map((item) => `
              <button class="matrix-row" data-open="${item.slug}" style="--accent:${item.color}">
                <strong>${escapeHtml(item.title)}</strong>
                <i>${escapeHtml(complianceText(item))}</i>
                <em>${escapeHtml(masteryBand(item))}</em>
              </button>
            `).join("")}
          </div>
        </article>
        <article class="cover-board">
          <div class="kicker">Course covers</div>
          <h2>Обложки дисциплин</h2>
          <div class="cover-stack">
            ${sorted.slice(0, 3).map((item, idx) => `
              <button class="cover-card cover-${idx + 1}" data-open="${item.slug}" style="--accent:${item.color}">
                <span>${escapeHtml(providerOf(item))}</span>
                <strong>${escapeHtml(item.title)}</strong>
                <small>${item.stats.sections} модулей · ${item.stats.cards} вопросов</small>
              </button>
            `).join("")}
          </div>
        </article>
      </section>
      <section class="mastery-studio" id="mastery">
        <article class="mastery-map">
          <div class="panel-head">
            <div>
              <div class="kicker">Mastery map</div>
              <h2>Навыки, а не папки</h2>
            </div>
            <span class="status-chip">practice-first</span>
          </div>
          <div class="mastery-lanes">
            ${sorted.slice(0, 6).map((item) => `
              <button class="mastery-lane" data-open="${item.slug}" style="--accent:${item.color}">
                <strong>${escapeHtml(item.title)}</strong>
                <span>${escapeHtml(practiceSignal(item))}</span>
                <i><b style="width:${coveragePercent(item)}%"></b></i>
              </button>
            `).join("")}
          </div>
        </article>
        <article class="project-board">
          <div class="kicker">Project lab</div>
          <h2>Практика</h2>
          <p>Каждая дисциплина должна заканчиваться артефактом: таблицей метрик, картой решения, UX-разбором, API-схемой или управленческим кейсом.</p>
          <div class="project-prompts">
            ${focus.slice(0, 3).map((item) => `
              <button data-open="${item.slug}" style="--accent:${item.color}">
                <strong>${escapeHtml(item.title)}</strong>
                <span>${escapeHtml(practiceSignal(item))}</span>
              </button>
            `).join("")}
          </div>
        </article>
        <article class="guide-board">
          <div class="kicker">AI study guide</div>
          <h2>Notebook mode</h2>
          <p>Для каждого курса виден следующий формат переработки: summary, mind map, quiz или банк вопросов.</p>
          <div class="guide-list">
            ${focus.slice(0, 4).map((item) => `
              <button data-open="${item.slug}">
                <strong>${escapeHtml(studyGuideMode(item))}</strong>
                <span>${escapeHtml(item.title)}</span>
              </button>
            `).join("")}
          </div>
        </article>
      </section>
      <section class="course-matrix" id="courses">
        ${groups.map((group) => `
          <div class="provider-lane">
            <div class="lane-title">
            <div>
                <div class="kicker">${escapeHtml(group.provider)}</div>
                <h2>${group.provider === "Бауманка" ? "Инженерный трек" : group.provider === "ВШЭ" ? "Университетские дисциплины" : "Кураторские базы"}</h2>
            </div>
              <span class="status-chip">${group.items.length} курсов</span>
          </div>
            <div class="course-table">
              ${group.items.map(renderCourseCard).join("")}
            </div>
          </div>
        `).join("")}
      </section>
    `}
  `);
}

function renderCourseCard(item) {
  return `
    <article class="course-row" data-open="${item.slug}" style="--accent:${item.color}">
      <div class="course-row-main">
        <strong>${escapeHtml(item.title)}</strong>
        <p>${escapeHtml(item.description)}</p>
      </div>
      <span class="row-stat">${item.stats.sections}<small>тем</small></span>
      <span class="row-stat">${item.stats.cards}<small>вопросы</small></span>
      <span class="row-readiness">${escapeHtml(readinessText(item))}</span>
      <span class="row-meter"><i style="width:${coveragePercent(item)}%"></i></span>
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
      if (hay.includes(q)) hits.push({ discipline, card, type: "вопрос" });
      if (hits.length >= 24) break;
    }
    if (hits.length >= 24) break;
  }
  return `
    <section class="search-board">
      <div class="panel-head">
      <div>
          <div class="kicker">Глобальный поиск</div>
          <h2>Поиск по базе</h2>
        <div class="muted">Найдено: ${hits.length}. Нажми результат, чтобы открыть дисциплину.</div>
      </div>
      </div>
      <div class="search-results">
      ${hits.length ? hits.map((hit) => `
        <article class="search-hit" data-open="${hit.discipline.slug}">
          <strong>${escapeHtml(hit.discipline.short)} · ${escapeHtml(hit.type)}</strong>
          <div>${escapeHtml(hit.section?.title || hit.card?.term || "")}</div>
          <div class="muted">${escapeHtml(hit.section?.summary || hit.card?.topic || "")}</div>
        </article>
      `).join("") : `<div class="empty">Ничего не найдено. Попробуй другое слово.</div>`}
      </div>
    </section>
  `;
}

function renderDiscipline() {
  const item = currentDiscipline();
  const tab = state.tab === "cards" ? "bank" : state.tab === "export" ? "read" : state.tab;
  state.tab = tab;
  const coverUnits = item.document.sections.slice(0, 4);
  const nextSection = item.document.sections.find((section, idx) => idx >= 2 && lessonKind(section) !== "reference") || item.document.sections[0];
  const inner = `
    <section class="course-studio" style="--accent:${item.color}">
      <div class="studio-masthead" id="overview">
        <div class="studio-copy">
          <div class="kicker">${escapeHtml(providerOf(item))}</div>
          <h1>${escapeHtml(item.title)}</h1>
          <p>${escapeHtml(item.description)}</p>
          <div class="quick-actions">
            <span class="status-chip">${escapeHtml(readinessText(item))}</span>
            <span class="status-chip">${item.stats.sections} тем · ${item.stats.cards} задач</span>
          </div>
        </div>
        <aside class="course-cover-panel" aria-label="Course cover">
          <div class="cover-topline"><span>${escapeHtml(providerOf(item))}</span><span>${escapeHtml(pacingLabel(item))}</span></div>
          <div class="cover-syllabus">
            ${coverUnits.map((section, idx) => `
              <span class="cover-unit">
                <i>${String(idx + 1).padStart(2, "0")}</i>
                <span>${escapeHtml(section.title)}</span>
              </span>
            `).join("")}
          </div>
          <div class="cover-bottomline"><span>${item.stats.sections} модулей</span><span>${item.stats.cards} вопросов</span></div>
        </aside>
        <aside class="studio-inspector">
          <div><strong>${item.stats.sections}</strong><span>темы</span></div>
          <div><strong>${item.stats.cards}</strong><span>вопросов</span></div>
          <div><strong>${coveragePercent(item)}%</strong><span>плотность</span></div>
          <span class="row-meter"><i style="width:${coveragePercent(item)}%"></i></span>
        </aside>
      </div>
      <div class="course-control-strip">
        <div class="control-tile accent">
          <span>Далее</span>
          <strong>${escapeHtml(nextActionLabel(item))}</strong>
          <small>${escapeHtml(nextSection?.title || "Открыть материал")}</small>
        </div>
        <div class="control-tile">
          <span>План</span>
          <strong>${escapeHtml(scheduleWindow(0))}</strong>
          <small>${escapeHtml(pacingLabel(item))} · серия ${streakDays(item)} дней</small>
        </div>
        <div class="control-tile">
          <span>Повтор</span>
          <strong>${item.stats.cards}</strong>
        </div>
        <div class="control-tile">
          <span>Статус</span>
          <strong>${coveragePercent(item)}%</strong>
          <small>${escapeHtml(complianceText(item))}</small>
        </div>
      </div>
      <div class="mode-switch">
        <button class="tab-button ${tab === "read" ? "active" : ""}" data-tab="read">Материал</button>
        <button class="tab-button ${tab === "bank" ? "active" : ""}" data-tab="bank">Банк</button>
      </div>
      ${tab === "read" ? `${renderCoursePlaybook(item)}${renderCourseTimeline(item)}${renderCourseProjectLab(item)}` : ""}
      ${tab === "bank" ? renderBank(item) : renderRead(item)}
    </section>
  `;
  shell(inner);
  document.querySelectorAll("[data-tab]").forEach((button) => {
    button.addEventListener("click", () => {
      state.tab = button.dataset.tab;
      setHash(state.discipline, state.tab);
      render();
      resetScroll();
    });
  });
  bindToc();
  bindCards(item);
}

function renderCoursePlaybook(item) {
  const units = item.document.sections.slice(0, 6);
  return `
    <section class="course-playbook syllabus-board" id="playbook">
      <article class="syllabus-summary">
        <div>
          <div class="kicker">Syllabus</div>
          <h2>Карта курса</h2>
          <p>Модули идут как LMS-outline: сначала ориентация, затем core-темы, практика и повторение.</p>
        </div>
        <div class="syllabus-metrics">
          <span><strong>${item.stats.sections}</strong>модулей</span>
          <span><strong>${item.stats.cards}</strong>вопросов</span>
          <span><strong>${coveragePercent(item)}%</strong>готовность</span>
        </div>
      </article>
      <div class="syllabus-list">
        ${units.map((section, idx) => `
          <a href="#/d/${item.slug}/read" data-section="${section.id}" class="syllabus-unit">
            <span>${String(idx + 1).padStart(2, "0")}</span>
            <div>
              <strong>${escapeHtml(section.title)}</strong>
              <small>${escapeHtml(unitLabel(section, idx))} · ${lessonEta(section)} мин · ${escapeHtml(moduleState(idx))}</small>
            </div>
            <em>${escapeHtml(lessonKind(section))}</em>
          </a>
        `).join("")}
      </div>
    </section>
  `;
}

function renderCourseTimeline(item) {
  const modules = item.document.sections.slice(0, 6);
  return `
    <section class="course-timeline" id="schedule">
      <div>
        <div class="kicker">Course schedule</div>
        <h2>Модули, условия, контроль</h2>
        <p>Линейный outline как в LMS: чтение, практика, тесты и completion-статусы видны до входа в длинный материал.</p>
      </div>
      <div class="timeline-list">
        ${modules.map((section, idx) => `
          <a href="#/d/${item.slug}/read" data-section="${section.id}" class="timeline-row">
            <span class="completion-dot ${idx < 2 ? "done" : ""}"></span>
            <strong>${escapeHtml(section.title)}</strong>
            <small>${escapeHtml(lessonKind(section))} · ${lessonEta(section)} мин · ${escapeHtml(scheduleWindow(idx))}</small>
          </a>
        `).join("")}
      </div>
    </section>
  `;
}

function renderCourseProjectLab(item) {
  const projectSections = item.document.sections
    .filter((section) => ["practice", "quiz", "reference"].includes(lessonKind(section)))
    .slice(0, 4);
  const selected = projectSections.length ? projectSections : item.document.sections.slice(0, 4);
  return `
    <section class="course-project-lab" id="project">
      <article class="project-brief">
        <div class="kicker">Class project</div>
        <h2>${escapeHtml(practiceSignal(item))}</h2>
        <p>Собери один проверяемый результат по курсу: не пересказ, а артефакт, который можно положить в портфолио или использовать на экзамене.</p>
      </article>
      <div class="deliverable-list">
        ${selected.map((section, idx) => `
          <a href="#/d/${item.slug}/read" data-section="${section.id}" class="deliverable-row">
            <span>${String(idx + 1).padStart(2, "0")}</span>
            <strong>${escapeHtml(section.title)}</strong>
            <small>${escapeHtml(lessonKind(section))} · ${lessonEta(section)} мин</small>
          </a>
        `).join("")}
      </div>
      <aside class="study-guide-card">
        <div class="kicker">Guide output</div>
        <h3>${escapeHtml(studyGuideMode(item))}</h3>
        <p>Сначала выдели тезисы и слабые места, потом переходи к quiz и банку вопросов.</p>
      </aside>
    </section>
  `;
}

function renderRead(item) {
  const sections = state.query.trim()
    ? item.document.sections.filter((section) => `${section.title} ${section.plain}`.toLowerCase().includes(state.query.trim().toLowerCase()))
    : item.document.sections;
  const briefHidden = state.briefHidden;
  return `
    <div class="reader-grid ${briefHidden ? "brief-hidden" : ""}" id="material">
      <aside class="lesson-rail">
        <div class="rail-label">Темы курса</div>
        ${item.document.sections.map((section) => `
          <a href="#/d/${item.slug}/read" data-section="${section.id}">
            <span class="toc-num" style="background:${item.color}">${section.number}</span>
            <span>${escapeHtml(section.title)}</span>
          </a>
        `).join("")}
      </aside>
      <main class="lesson-stack">
        ${briefHidden ? `<button class="brief-restore" type="button" data-brief-toggle="show">Показать brief</button>` : ""}
        ${item.document.intro ? `<details class="lesson-card" open><summary><span class="toc-num">0</span><span><h3>Контекст курса</h3><div class="summary">Вводный блок из markdown-экспорта.</div></span><span class="status-chip">intro</span></summary><div class="section-body">${renderMarkdown(item.document.intro)}</div></details>` : ""}
        ${sections.map((section, idx) => `
          <details class="lesson-card" id="${section.id}" ${idx < 4 ? "open" : ""}>
            <summary>
              <span class="toc-num" style="background:${item.color}">${section.number}</span>
              <span>
                <h3>${escapeHtml(section.title)}</h3>
                <div class="lesson-meta">
                  <span>${escapeHtml(lessonKind(section))}</span>
                  <span>${escapeHtml(lessonStatus(idx))}</span>
                  <span>${lessonEta(section)} мин</span>
                </div>
                <div class="summary">${escapeHtml(section.summary)}</div>
              </span>
              <span class="status-chip">${section.subsections.length} подпунктов</span>
            </summary>
            <div class="section-body">${renderMarkdown(section.markdown)}</div>
          </details>
        `).join("") || `<div class="empty">По этому запросу разделов нет.</div>`}
      </main>
      ${briefHidden ? "" : `
        <aside class="reader-brief">
          <div class="brief-head">
            <div>
              <div class="kicker">Brief</div>
              <h3>Как читать</h3>
            </div>
            <button class="brief-toggle" type="button" data-brief-toggle="hide">Скрыть</button>
          </div>
        <p>Иди сверху вниз по темам, затем переходи в банк задач. Если вопросов нет, значит курс пока находится на стадии raw/read-контура.</p>
          <div class="brief-metrics">
            <span>${item.stats.sections} тем</span>
            <span>${item.stats.term_cards} терминов</span>
            <span>${item.stats.exam_cards} exam</span>
          </div>
          <div class="brief-plan">
            <strong>Порядок работы</strong>
            <span>1. Прочитать core-модули</span>
            <span>2. Закрыть practice/quiz</span>
            <span>3. Перейти в банк задач</span>
          </div>
        </aside>
      `}
    </div>
  `;
}

function bindToc() {
  document.querySelectorAll("[data-brief-toggle]").forEach((button) => {
    button.addEventListener("click", () => {
      const scrollTop = window.scrollY;
      state.briefHidden = button.dataset.briefToggle === "hide";
      localStorage.setItem("ucp-miniapp-reader-brief", state.briefHidden ? "hidden" : "visible");
      render();
      requestAnimationFrame(() => window.scrollTo(0, scrollTop));
    });
  });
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

function cardKindLabel(card) {
  if (card.kind === "term") return "Термин";
  if (card.kind === "exam") return "Экзамен";
  return "Задача";
}

function cardDifficulty(card) {
  if (card.kind === "term") return "Easy";
  if ((card.answer || "").length > 900) return "Hard";
  return "Medium";
}

function difficultyLabel(level) {
  if (level === "Easy") return "Легко";
  if (level === "Medium") return "Средне";
  if (level === "Hard") return "Сложно";
  return level;
}

function cardSourceLabel(card) {
  return card.topic || "Без раздела";
}

function cardSectionLabel(card) {
  return String(card.topic || cardSourceLabel(card) || "Без раздела")
    .replace(/^95\s+(Экзамен|Термины)\s*[-–]\s*/i, "")
    .replace(/\s+UCP\s+test\s+bank$/i, "")
    .trim() || "Без раздела";
}

function cardQuestion(card) {
  const term = String(card.term || "").trim();
  if (!term) return "Какой ответ нужно выбрать?";
  if (/[?？]$/.test(term)) return term;
  if (card.kind === "term") return `Какое ключевое слово пропущено в определении понятия «${term}»?`;
  return `Какой термин или фрагмент пропущен в вопросе «${term}»?`;
}

function cardsFor(item) {
  let cards = item.cards || [];
  if (state.cardKind !== "all") cards = cards.filter((card) => card.kind === state.cardKind);
  cards = [...cards];
  if (state.cardSort === "title") {
    cards.sort((a, b) => (a.term || "").localeCompare(b.term || "", "ru"));
  } else if (state.cardSort === "difficulty") {
    const rank = { Hard: 0, Medium: 1, Easy: 2 };
    cards.sort((a, b) => (rank[cardDifficulty(a)] ?? 9) - (rank[cardDifficulty(b)] ?? 9) || (a.term || "").localeCompare(b.term || "", "ru"));
  } else if (state.cardSort === "kind") {
    cards.sort((a, b) => (a.kind || "").localeCompare(b.kind || "", "ru") || (a.topic || "").localeCompare(b.topic || "", "ru"));
  } else {
    cards.sort((a, b) => (a.topic || a.source_path || "").localeCompare(b.topic || b.source_path || "", "ru") || (a.term || "").localeCompare(b.term || "", "ru"));
  }
  return cards;
}

function renderBankControls() {
  return `
    <div class="bank-controls" aria-label="Фильтры банка">
      <div class="segmented-control">
        <button class="${state.cardKind === "all" ? "active" : ""}" data-card-kind="all">Все</button>
        <button class="${state.cardKind === "term" ? "active" : ""}" data-card-kind="term">Термины</button>
        <button class="${state.cardKind === "exam" ? "active" : ""}" data-card-kind="exam">Экзамен</button>
      </div>
      <div class="segmented-control">
        <button class="${state.cardSort === "topic" ? "active" : ""}" data-card-sort="topic">Тема</button>
        <button class="${state.cardSort === "title" ? "active" : ""}" data-card-sort="title">Вопрос</button>
        <button class="${state.cardSort === "difficulty" ? "active" : ""}" data-card-sort="difficulty">Сложность</button>
        <button class="${state.cardSort === "kind" ? "active" : ""}" data-card-sort="kind">Тип</button>
      </div>
    </div>
  `;
}

function renderBank(item) {
  const cards = cardsFor(item);
  const totalCards = (item.cards || []).length;
  const index = Math.max(0, Math.min(state.cardIndex, cards.length - 1));
  const card = cards[index];
  if (!card) return `
    <section class="bank-view" id="bank">
      <div class="bank-toolbar">
        <div class="bank-heading">
          <h2>Банк задач</h2>
          <div class="bank-count" aria-label="0 задач"><strong>0</strong></div>
        </div>
        ${renderBankControls()}
      </div>
      <div class="empty">${totalCards ? "В выбранном фильтре нет задач." : "Для этой дисциплины пока нет вопросов."}</div>
    </section>
  `;
  const pct = Math.round(((index + 1) / cards.length) * 100);
  return `
    <section class="bank-view" id="bank">
      <div class="bank-toolbar">
        <div class="bank-heading">
          <h2>Банк задач</h2>
          <div class="bank-count" aria-label="${cards.length} ${escapeHtml(pluralRu(cards.length, "задача", "задачи", "задач"))}">
            <strong>${cards.length}</strong>
          </div>
        </div>
        ${renderBankControls()}
      </div>
      <div class="bank-grid">
        <aside class="problem-bank" aria-label="Список задач">
          <div class="problem-bank-head">
            <span>#</span>
            <span>Вопрос</span>
            <span>Тип</span>
            <span>Сложность</span>
          </div>
          ${cards.map((problem, idx) => `
            <button class="problem-row ${idx === index ? "active" : ""}" data-card-index="${idx}">
              <span>${String(idx + 1).padStart(2, "0")}</span>
              <strong>${escapeHtml(cardQuestion(problem))}</strong>
              <i>${escapeHtml(cardKindLabel(problem))}</i>
              <em class="difficulty-${cardDifficulty(problem).toLowerCase()}">${escapeHtml(difficultyLabel(cardDifficulty(problem)))}</em>
              <small>${escapeHtml(cardSectionLabel(problem))}</small>
            </button>
          `).join("")}
        </aside>
        <article class="practice-panel">
          <div class="practice-head">
            <div>
              <div class="kicker">Задание ${index + 1} / ${cards.length}</div>
              <h3>${escapeHtml(cardQuestion(card))}</h3>
            </div>
            <span class="difficulty-pill difficulty-${cardDifficulty(card).toLowerCase()}">${escapeHtml(difficultyLabel(cardDifficulty(card)))}</span>
          </div>
          <div class="task-meta">
            <span><strong>Раздел / тема</strong>${escapeHtml(cardSectionLabel(card))}</span>
            <span><strong>Тип</strong>${escapeHtml(cardKindLabel(card))}</span>
            <span><strong>${card.kind === "term" ? "Понятие" : "Вопрос"}</strong>${escapeHtml(card.term || "по формулировке")}</span>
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
          <div class="bank-progress">
            <div class="progress-bar"><span style="width:${pct}%"></span></div>
            <span>${index + 1} / ${cards.length}</span>
          </div>
          <div class="grade-grid" aria-label="Оценка ответа">
            <button data-grade="again">Снова</button>
            <button data-grade="hard">Сложно</button>
            <button data-grade="good">Норм</button>
            <button data-grade="easy">Легко</button>
          </div>
          <div class="quick-actions">
            <button class="primary-button" data-next-card>Следующая</button>
            <button class="action-link" data-show-answer>Показать ответ</button>
            <button class="action-link" data-reset-cards>Сначала</button>
          </div>
        </article>
      </div>
    </section>
  `;
}

function bindCards(item) {
  if (state.tab !== "bank") return;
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
  document.querySelectorAll("[data-grade]").forEach((button) => {
    button.addEventListener("click", () => {
      const cards = cardsFor(item);
      state.cardIndex = cards.length ? (state.cardIndex + 1) % cards.length : 0;
      state.answered = null;
      state.showAnswer = false;
      localStorage.setItem(progressKey(item.slug), String(state.cardIndex));
      render();
    });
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
  document.querySelectorAll("[data-card-sort]").forEach((button) => {
    button.addEventListener("click", () => {
      state.cardSort = button.dataset.cardSort;
      state.cardIndex = 0;
      state.answered = null;
      state.showAnswer = false;
      render();
    });
  });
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
