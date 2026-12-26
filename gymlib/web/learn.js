"use strict";

// Learn mode: the course map, a lesson, and lesson reviews. Loaded before app.js and uses its helpers
// ($, api, esc, md, enhance, bar, toast, showView) when its functions run. Grading happens on the server
// (gymlib/learning.py): answers and explanations only arrive once a question is resolved.

const L = { course: null, lesson: null, review: null, places: {}, drafts: {}, openModules: new Set() };
const LESSON_ICON = { new: "○", learning: "◐", done: "✓", tested_out: "✓", skipped: "–" };
const LESSON_STATUS = { new: "not started", learning: "in progress", done: "done", tested_out: "tested out", skipped: "skipped" };
const BLOCK_LABEL = { predict: "Predict", quiz: "Check", arrange: "Put in order", explain: "Explain", run: "Run it", trace: "Step through", hand: "By hand", pattern: "Which technique fits?" };
const PLAN_CHIP = { check: "check first", skip: "skipped by your plan" };

const el = (tag, cls, html) => {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (html !== undefined) node.innerHTML = html;
  return node;
};
const inlineMd = (text) => (window.marked && window.marked.parseInline ? window.marked.parseInline(text || "") : esc(text));
const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
const lessonFinished = (x) => x.status === "done" || x.status === "tested_out";

// Lesson prose is ordinary Markdown. md() in app.js also forces a line break before lines such as "Similar: ...",
// which suits problem statements but would split a wrapped paragraph that happens to start a line with "Space: ...".
function lessonMd(text) {
  return window.marked ? window.marked.parse(text || "", { mangle: false, headerIds: false }) : `<pre>${esc(text)}</pre>`;
}

function mdBox(text, cls = "md") {
  const box = el("div", cls, lessonMd(text));
  enhance(box);
  return box;
}

function codeBox(code, lang = "python") {
  const pre = el("pre", "lcode");
  const c = el("code", `language-${lang}`);
  c.textContent = code;
  pre.append(c);
  enhance(pre);
  return pre;
}

function progressText(x) {
  const q = x.progress.questions;
  const e = x.progress.exercises;
  const parts = [`questions ${q.done}/${q.total}`];
  if (e.total) parts.push(`${e.total === 1 ? "exercise" : "exercises"} ${e.done}/${e.total}`);
  return parts.join(" · ");
}

// ----------------------------------------------------------------------------- course map

async function showLearn() {
  showView("learn");
  const box = $("#learn");
  let c;
  try {
    c = await api("GET", "/api/learn");
  } catch (e) {
    box.innerHTML = `<h1>Learn</h1><p class="lock">${esc(e.message)}</p>`;
    return;
  }
  L.course = c;
  L.lesson = null;
  renderCourse(false);
  renderTree();
}

function levelChooser(c) {
  const pick = (name, x, on) =>
    `<label class="level-pick"><input type="radio" name="${name}" value="${x.id}"${on ? " checked" : ""}><span><b>${esc(x.label)}</b><br><span class="muted small">${esc(x.about)}</span></span></label>`;
  return `<section class="card" id="level-form"><h2>Where do you start?</h2>
    <p class="muted">Two questions. They change how lessons open and how much time a first attempt gets, nothing else. Every lesson stays available, and you can change your answers at any time.</p>
    ${
      c.placement.questions
        ? `<p>Not sure? <a href="#learn/placement"><b>Take the placement check</b></a> <span class="muted small">${c.placement.questions} short questions. It proposes a level and the modules you can skip; you decide.</span></p>`
        : ""
    }
    <h3>How well do you know data structures and algorithms?</h3>
    <div class="levels">${c.levels.map((lv) => pick("level", lv, c.level === lv.id)).join("")}</div>
    <h3>How well do you know ${esc(c.knows.name)}?</h3>
    <div class="levels">${c.knows.options.map((x) => pick("knows", x, c.knows.value === x.id)).join("")}</div>
    <p><button class="primary" id="level-save">Save</button> <span class="muted small">Work in another language? Choose it in the top bar first: the second question is asked for each language.</span></p></section>`;
}

async function saveLevel() {
  const value = (name) => ($(`#level-form input[name="${name}"]:checked`) || {}).value;
  const body = { level: value("level"), knows: value("knows") };
  if (!body.level) return toast("Choose an answer to the first question.");
  try {
    L.course = await api("POST", "/api/learn/level", body);
    renderCourse(false);
  } catch (e) {
    toast(e.message, "error");
  }
}

function lessonRow(x, titles) {
  const meta = [`${x.minutes} min`];
  if (x.kind === "lab") meta.unshift(`<span class="chip lab">lab: build it yourself</span>`);
  if (x.tier === "deep") meta.push("goes deeper, optional");
  if (x.status === "learning") meta.push(progressText(x));
  else if (x.status !== "new") meta.push(LESSON_STATUS[x.status]);
  if (x.review_due) meta.push(`<span class="due">↻ review due</span>`);
  const open = x.requires.filter((r) => titles[r] && !titles[r].finished);
  const needs =
    x.status === "new" && open.length
      ? `<div class="muted small">Builds on: ${open.map((r) => `<a href="#learn/${esc(r)}">${esc(titles[r].title)}</a>`).join(", ")}</div>`
      : "";
  return `<li class="lesson s-${x.status}"><span class="licon" title="${LESSON_STATUS[x.status]}">${LESSON_ICON[x.status]}</span>
    <div><a class="ltitle" href="#learn/${esc(x.id)}">${esc(x.title)}</a> <span class="muted small">${meta.join(" · ")}</span>
    <div class="muted small">${inlineMd(x.summary)}</div>${needs}</div></li>`;
}

function renderCourse(choosing) {
  const c = L.course;
  const box = $("#learn");
  if (!c.modules.length) {
    box.innerHTML = `<h1>Learn</h1><p class="muted">There are no lessons yet. Lessons live in <code>learn/</code>.</p>`;
    return;
  }
  const titles = {};
  c.modules.forEach((m) => m.lessons.forEach((x) => (titles[x.id] = { title: x.title, finished: lessonFinished(x) })));
  let html = `<h1>Learn</h1>
    <p class="muted">Short lessons on the ideas that the gym then drills. Each one asks you to predict, complete and write before
    it lets you go, and brings its questions back after a few days.${c.parts.length > 1 ? ` The course has ${c.parts.length} parts that you can take in any order:
    ${c.parts.map((p) => `<a href="#learn" data-part="${esc(p.id)}">${esc(p.title)}</a>`).join(" and ")}.` : ""}</p>`;
  if (c.problems.length) html += `<div class="banner warn"><b>Some lessons could not be read.</b><br>${c.problems.map(esc).join("<br>")}</div>`;
  if (c.level === null || choosing) html += levelChooser(c);
  if (c.level !== null) {
    const steps = [];
    if (c.reviews_due)
      steps.push(`<li class="todo"><span class="check">↻</span><a href="#learn/review"><b>Review ${plural(c.reviews_due, "lesson")}</b></a>
        <span class="muted small">a few questions from lessons you finished, about ${Math.max(2, c.reviews_due * 2)} min</span></li>`);
    if (c.next)
      steps.push(`<li class="todo"><span class="check">→</span><a href="#learn/${esc(c.next.id)}"><b>${c.next.status === "new" ? "Start" : "Continue"}: ${esc(c.next.title)}</b></a>
        <span class="muted small">${c.next.minutes} min${c.next.status === "learning" ? ` · ${progressText(c.next)}` : ""}</span></li>`);
    if (c.patterns.ready)
      steps.push(`<li class="todo"><span class="check">◇</span><a href="#learn/patterns"><b>Mixed practice: which technique fits?</b></a>
        <span class="muted small">${plural(c.patterns.unlocked, "problem")} from the lessons behind you${c.patterns.new ? `, ${c.patterns.new} new` : ""}${c.patterns.missed ? `, ${c.patterns.missed} to retry` : ""} · about 5 min</span></li>`);
    const plan = c.planner;
    if (plan && plan.set && !plan.finished) {
      const week = plan.this_week.length ? `this week: ${plan.this_week.map((x) => esc(x.id)).join(", ")}` : "nothing new is planned for the rest of this week";
      const state = plan.fits ? "on track" : `needs ${plan.needed_hours} h a week to finish in time`;
      steps.push(`<li class="todo"><span class="check">▦</span><a href="#learn/plan"><b>Your plan: week ${plan.week} of ${plan.weeks}</b></a>
        <span class="muted small">${week} · ${state}</span></li>`);
    }
    // the other parts of the course that have a lesson waiting: they are independent, so either can go on
    const others = c.parts.filter((p) => p.next && !(c.next && p.next.id === c.next.id));
    others.forEach((p) =>
      steps.push(`<li class="todo"><span class="check">→</span><a href="#learn/${esc(p.next.id)}">${esc(p.title)}: ${esc(p.next.title)}</a>
        <span class="muted small">${p.next.minutes} min · ${p.done}/${p.total} done in this part</span></li>`),
    );
    const label = (c.levels.find((lv) => lv.id === c.level) || {}).label || c.level;
    const known = c.knows.options.find((x) => x.id === c.knows.value);
    const knownText = known ? ` · ${esc(known.label)}` : ` · New to ${esc(c.knows.name)}, or used to it? <button class="link" id="knows-ask">say which</button>`;
    const planLink = plan && !plan.set && plan.lessons.core ? ` · <a href="#learn/plan">plan your weeks</a>` : "";
    const placed = !c.placement.questions
      ? ""
      : c.placement.taken
        ? ` · placement check taken ${fmtDate(c.placement.taken)} · <a href="#learn/placement">see it or take it again</a>`
        : ` · <a href="#learn/placement">take the placement check</a>`;
    html += `<section class="card"><h2>Next <span class="muted small">${c.done}/${c.total} lessons done</span></h2>${bar(c.done, c.total)}
      <ul class="todos next-steps">${steps.join("") || `<li class="muted">Every lesson is done. The gym is where you keep them sharp.</li>`}</ul>
      ${choosing ? "" : `<p class="muted small">Your level: ${esc(label)}${knownText} · <button class="link" id="level-change">change</button>${placed}${planLink}</p>`}</section>`;
  }
  let part = null;
  for (const m of c.modules) {
    if (c.parts.length > 1 && m.part !== part) {
      const p = c.parts.find((x) => x.id === m.part);
      const check = c.level === null || !p.placement.questions || part === null ? "" : ` · <a href="#learn/placement/${esc(p.id)}">${p.placement.taken ? "see its placement check" : "take its placement check"}</a>`;
      part = m.part;
      html += `<h2 class="part" id="part-${esc(p.id)}">${esc(p.title)} <span class="muted small">${p.done}/${p.total} lessons${check}</span></h2>`;
    }
    html += `<section class="card module"><h2>${esc(m.title)} <span class="muted small">${m.done}/${m.total}</span>${
      m.optional ? ` <span class="chip">${esc(m.optional)}</span>` : ""
    }${m.plan ? ` <span class="chip">${PLAN_CHIP[m.plan]}</span>` : ""}</h2><p class="muted">${esc(m.summary)}</p><ul class="lessons">${m.lessons.map((x) => lessonRow(x, titles)).join("")}</ul></section>`;
  }
  box.innerHTML = html;
  const save = $("#level-save");
  if (save) save.onclick = saveLevel;
  box.querySelectorAll("[data-part]").forEach(
    (a) =>
      (a.onclick = (ev) => {
        ev.preventDefault();
        $(`#part-${a.dataset.part}`).scrollIntoView({ block: "start" });
      }),
  );
  const change = $("#level-change");
  if (change) change.onclick = () => renderCourse(true);
  const ask = $("#knows-ask");
  if (ask) ask.onclick = () => renderCourse(true);
}

// ----------------------------------------------------------------------------- lessons in the sidebar

// The course with one line for each lesson, and under the open lesson its outline: headings, and questions with
// what is answered.
async function renderLessonTree() {
  const nav = $("#tree");
  if (!L.course) {
    nav.innerHTML = `<p class="muted small tree-note">Loading…</p>`;
    try {
      L.course = await api("GET", "/api/learn");
    } catch (e) {
      nav.innerHTML = `<p class="muted small tree-note">${esc(e.message)}</p>`; // locked during a mock round
      return;
    }
    if (S.sideMode !== "lessons") return;
  }
  const words = plainWords($("#filter").value).split(" ").filter(Boolean);
  const here = !$("#view-learn").hidden && L.lesson ? L.lesson.id : S.detail && S.detail.lesson ? S.detail.lesson.id : null;
  let html = "";
  for (const m of L.course.modules) {
    const shown = m.lessons.filter((x) => words.every((w) => plainWords(`${x.id} ${x.title} ${m.title}`).includes(w)));
    if (!shown.length) continue;
    const open = words.length || L.openModules.has(m.id) || shown.some((x) => x.id === here);
    html += `<details data-module="${esc(m.id)}"${open ? " open" : ""}><summary>${esc(m.title)}<span class="count">${m.lessons.filter(lessonFinished).length}/${m.lessons.length}</span></summary>`;
    for (const x of shown) {
      html += `<a class="item s-${x.status === "learning" ? "progress" : lessonFinished(x) ? "solved" : "new"}${x.id === here ? " active" : ""}" href="#learn/${esc(x.id)}" title="${esc(x.title)} · ${x.minutes} min · ${LESSON_STATUS[x.status]}">
        <span class="icon">${LESSON_ICON[x.status]}</span><span class="t">${esc(x.title)}</span></a>`;
      if (x.id === here && L.lesson && L.lesson.id === here && !$("#view-learn").hidden) html += outline(L.lesson);
    }
    html += `</details>`;
  }
  nav.innerHTML = html || `<p class="muted small tree-note">No match.</p>`;
  nav.querySelectorAll("details").forEach((d) =>
    d.addEventListener("toggle", () => {
      if (words.length) return;
      if (d.open) L.openModules.add(d.dataset.module);
      else L.openModules.delete(d.dataset.module);
    }),
  );
  nav.querySelectorAll("[data-goto]").forEach((b) => {
    b.onclick = () => {
      const [key, n] = b.dataset.goto.split("|");
      const block = [...document.querySelectorAll("#learn .lesson-body > [data-key]")].find((x) => x.dataset.key === key);
      const to = n ? block && block.querySelectorAll("h2, h3")[Number(n)] : block;
      if (to) to.scrollIntoView({ block: "start" });
      document.body.classList.remove("list-open");
    };
  });
  const active = nav.querySelector(".item.active");
  if (active) active.scrollIntoView({ block: "nearest" });
}

function outline(v) {
  const rows = [];
  for (const b of v.blocks) {
    if (b.kind === "md") {
      const box = el("div", "", lessonMd(b.text));
      box.querySelectorAll("h2, h3").forEach((h, i) => rows.push(`<button class="ol-head" data-goto="${esc(b.key)}|${i}">${esc(h.textContent)}</button>`));
    } else if (b.kind === "exercise") {
      rows.push(`<button class="ol-q" data-goto="${esc(b.key)}"><span class="icon">${b.passed ? "✓" : "○"}</span><span class="ol-text" title="${esc(b.title)}">${esc(b.title)}</span></button>`);
    } else if (b.state !== undefined) {
      const [icon, said] = !b.state ? ["○", "not answered"] : b.state.ok ? ["✓", "answered"] : ["◐", "tried"];
      rows.push(`<button class="ol-q" data-goto="${esc(b.key)}" title="${said}"><span class="icon">${icon}</span>${BLOCK_LABEL[b.kind]}</button>`);
    } else if (b.kind === "trace") {
      rows.push(`<button class="ol-q" data-goto="${esc(b.key)}"><span class="icon">▷</span>${BLOCK_LABEL.trace}</button>`);
    }
  }
  return `<div class="outline" role="group" aria-label="In this lesson">${rows.join("")}</div>`;
}

// ----------------------------------------------------------------------------- lesson view

// Where a learner is in a lesson, and what they have typed but not sent: kept while the page is open, so that a look
// at an exercise, at a cheat sheet or at another language does not lose it.
const lessonScroller = () => {
  const view = $("#view-learn");
  return view.scrollHeight > view.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(view).overflowY) ? view : document.scrollingElement;
};
const placeKey = (v) => `${v.id} ${v.mode}`;

function rememberPlace() {
  const body = $("#learn .lesson-body");
  if (!L.lesson || !body || $("#view-learn").hidden) return;
  const place = {};
  const drafts = (L.drafts[L.lesson.id] = L.drafts[L.lesson.id] || {}); // also of blocks that are not shown now: another language
  const top = Math.max(0, $("#view-learn").getBoundingClientRect().top);
  const at = [...body.children].find((x) => x.getBoundingClientRect().bottom > top);
  if (at && lessonScroller().scrollTop > 0) Object.assign(place, { key: at.dataset.key, offset: at.getBoundingClientRect().top - top });
  body.querySelectorAll("[data-key]").forEach((node) => {
    const fields = [...node.querySelectorAll("textarea.answer")].map((x) => x.value);
    const code = [...node.querySelectorAll(".CodeMirror")].map((x) => x.CodeMirror.getValue());
    if (fields.some(Boolean) || code.length) drafts[node.dataset.key] = { fields, code };
    else if (fields.length) delete drafts[node.dataset.key];
  });
  L.places[placeKey(L.lesson)] = place;
}

function restorePlace(v) {
  const place = L.places[placeKey(v)];
  const body = $("#learn .lesson-body");
  if (!body) return;
  const byKey = {};
  body.querySelectorAll("[data-key]").forEach((node) => (byKey[node.dataset.key] = node));
  for (const [key, draft] of Object.entries(L.drafts[v.id] || {})) {
    if (!byKey[key]) continue;
    byKey[key].querySelectorAll("textarea.answer").forEach((x, i) => {
      if (draft.fields[i] && !x.value) {
        x.value = draft.fields[i];
        x.dispatchEvent(new Event("input", { bubbles: true }));
      }
    });
    byKey[key].querySelectorAll(".CodeMirror").forEach((x, i) => {
      if (draft.code[i] !== undefined && draft.code[i] !== x.CodeMirror.getValue()) x.CodeMirror.setValue(draft.code[i]);
    });
  }
  const at = place && place.key && byKey[place.key];
  if (!at) return;
  const scroller = lessonScroller();
  scroller.scrollTop += at.getBoundingClientRect().top - Math.max(0, $("#view-learn").getBoundingClientRect().top) - place.offset;
}

async function showLesson(id, mode) {
  const side = Boolean(S.side); // switching the language opens the lesson again: keep the cheat sheet beside it
  showView("learn");
  const box = $("#learn");
  box.innerHTML = `<p class="muted">Loading…</p>`;
  let v;
  try {
    v = await api("POST", `/api/learn/lesson/${encodeURIComponent(id)}/open`, mode ? { mode } : {});
  } catch (e) {
    box.innerHTML = `<p class="crumbs"><a href="#learn">Learn</a></p><p class="lock">${esc(e.message)}</p>`;
    return;
  }
  L.lesson = v;
  document.title = `${v.title} — Training Gym`;
  box.innerHTML = "";
  box.append(el("p", "crumbs", `<a href="#learn">Learn</a> › ${esc(v.module_title)}`));
  box.append(el("h1", "", esc(v.title)));
  box.append(el("p", "muted lesson-meta"));
  if (v.mode === "check") {
    box.append(
      el(
        "div",
        "banner info",
        `<b>Check first.</b> These are the lesson's questions and its exercise, without the teaching. Get them all right at the
         first try and the lesson counts as tested out. <a href="#learn/${esc(v.id)}/full">Open the full lesson</a> whenever you want it.`,
      ),
    );
  }
  const open = v.requires.filter((r) => r.status !== "done" && r.status !== "tested_out");
  if (open.length && !lessonFinished(v)) {
    box.append(
      el("div", "banner info", `This lesson builds on ${open.map((r) => `<a href="#learn/${esc(r.id)}">${esc(r.title)}</a>`).join(" and ")}. Start there if this one feels steep.`),
    );
  }
  const body = el("div", "lesson-body");
  const ctx = { lessonId: v.id, review: false, level: v.learner_level, onUpdate: onLessonAnswer };
  for (const b of v.blocks) body.append(blockNode(b, ctx));
  box.append(body);
  box.append(el("div", "lesson-foot"));
  renderLessonChrome();
  noteStatus(v);
  $("#view-learn").scrollTop = 0;
  restorePlace(v);
  if (side) openSide();
}

// The lesson as the sidebar knows it, with what has just happened to it.
function noteStatus(v) {
  if (L.course) L.course.modules.forEach((m) => m.lessons.forEach((x) => x.id === v.id && Object.assign(x, { status: v.status, progress: v.progress })));
  renderTree();
}

function onLessonAnswer(r, b) {
  if (!r.lesson || !L.lesson) return;
  Object.assign(L.lesson, { status: r.lesson.status, progress: r.lesson.progress, due: r.lesson.due });
  const block = b && L.lesson.blocks.find((x) => x.key === b.key);
  if (block && r.state) block.state = r.state;
  noteStatus(L.lesson);
  renderLessonChrome();
  if (r.just_done) toast(r.lesson.status === "tested_out" ? "Lesson tested out ✓" : "Lesson complete ✓");
}

function renderLessonChrome() {
  const v = L.lesson;
  const meta = $("#learn .lesson-meta");
  if (meta) {
    meta.innerHTML = `${v.kind === "lab" ? `<span class="chip lab">lab: build it yourself</span> · ` : ""}about ${v.minutes} min${v.tier === "deep" ? " · goes deeper, optional" : ""} · <span class="chip s-${v.status}">${LESSON_STATUS[v.status]}</span> · ${progressText(v)} · <button class="link" data-side title="⌘/Ctrl+K">Cheat sheet</button>`;
    meta.querySelector("[data-side]").onclick = () => (S.side ? closeSide() : openSide());
  }
  const foot = $("#learn .lesson-foot");
  if (!foot) return;
  const q = v.progress.questions;
  const e = v.progress.exercises;
  let html = "";
  if (lessonFinished(v)) {
    html += `<div class="banner ok"><b>✓ ${v.status === "tested_out" ? "Tested out" : "Lesson complete"}.</b>
      ${v.due ? `<span class="next">A few of its questions come back on <b>${fmtDate(v.due)}</b>.</span>` : ""}</div>`;
    if (v.leads_to.length) {
      html += `<section class="card"><h2>Now use it in the gym</h2><p class="muted small">The same idea on a problem you have not seen, against the clock.</p>
        <ul class="todos">${v.leads_to
          .map((x) => `<li class="todo${x.passed ? " done" : ""}"><span class="check">${x.passed ? "✓" : "○"}</span><a href="#${esc(x.id)}">${idHtml(x.id)} · ${esc(x.title)}</a> <span class="muted small">${esc(x.difficulty)} · ${x.minutes} min</span></li>`)
          .join("")}</ul></section>`;
    }
  } else {
    const left = [];
    if (q.done < q.total) left.push(`answer ${plural(q.total - q.done, "more question")}`);
    if (e.done < e.total) left.push(`pass the ${e.total === 1 ? "exercise" : "exercises"} you write yourself`);
    html += `<section class="card"><h2>To finish this lesson</h2><p>${left.length ? left.join(", and ") : "Nothing left"}.</p>
      ${v.mode === "check" ? `<p class="muted small">Unsure about some of these? <a href="#learn/${esc(v.id)}/full">Open the full lesson</a>.</p>` : ""}
      <p class="muted small">${
        v.status === "skipped"
          ? `You skipped this lesson. <button class="link" data-skip="0">Put it back on the list</button>`
          : `Know this already and do not want to prove it? <button class="link" data-skip="1">Skip this lesson</button>`
      }</p></section>`;
  }
  html += `<p class="lesson-nav">${v.prev ? `<a class="button" href="#learn/${esc(v.prev)}">← Previous</a>` : ""}
    <a class="button" href="#learn">Course map</a>
    ${v.next ? `<a class="button${lessonFinished(v) ? " primary" : ""}" href="#learn/${esc(v.next)}">Next lesson →</a>` : ""}</p>
    <p class="muted small">${esc(v.path)}</p>`;
  foot.innerHTML = html;
  foot.querySelectorAll("[data-skip]").forEach(
    (b) =>
      (b.onclick = async () => {
        try {
          const r = await api("POST", `/api/learn/lesson/${v.id}/skip`, { skipped: b.dataset.skip === "1" });
          v.status = r.status;
          renderLessonChrome();
          noteStatus(v);
        } catch (err) {
          toast(err.message, "error");
        }
      }),
  );
}

// ----------------------------------------------------------------------------- blocks

function blockNode(b, ctx) {
  const node = blockBody(b, ctx);
  node.dataset.key = b.key;
  return node;
}

function blockBody(b, ctx) {
  if (b.kind === "md") return mdBox(b.text, "md lesson-md");
  if (b.kind === "note") {
    const node = el("aside", "lnote", `<div class="lnote-title">${esc(b.title)}</div>`);
    node.append(mdBox(b.text));
    return node;
  }
  if (b.kind === "run") return runNode(b);
  if (b.kind === "trace") return traceNode(b, ctx);
  if (b.kind === "hand") return handNode(b, ctx);
  if (b.kind === "exercise") return wrapOptional(exerciseNode(b), b.role === "complete", ctx);
  const node = { predict: predictNode, quiz: quizNode, pattern: quizNode, arrange: arrangeNode, explain: explainNode }[b.kind](b, ctx);
  return wrapOptional(node, b.kind === "arrange", ctx);
}

// Warm-up steps (ordering lines, completing code) are folded away for learners who chose the "refresh" level.
function wrapOptional(node, optional, ctx) {
  if (!optional || ctx.review || ctx.level !== "refresh") return node;
  const d = el("details", "optional-step", `<summary>Optional warm-up: ${esc(node.dataset.label || "practice step")}</summary>`);
  d.append(node);
  return d;
}

function shell(b, label, note = "") {
  const node = el("section", `lblock k-${b.kind}`);
  node.dataset.label = label;
  node.append(el("div", "lb-head", `<span class="lb-kind">${esc(label)}</span><span class="lb-state"></span><span class="muted small">${note}</span>`));
  return node;
}

function setState(node, state) {
  const chip = node.querySelector(".lb-state");
  node.classList.toggle("resolved", Boolean(state && state.ok));
  if (!chip) return;
  if (!state || !state.ok) chip.textContent = "";
  else if (state.first_ok) chip.innerHTML = `<span class="ok">✓ right first time</span>`;
  else chip.innerHTML = `<span class="muted">✓ answered</span>`;
}

// ctx.send, when given, replaces the lesson's own answer route (placement check, pattern practice).
async function sendAnswer(b, ctx, payload) {
  const r = ctx.send
    ? await ctx.send(b, payload)
    : await api("POST", `/api/learn/lesson/${encodeURIComponent(ctx.lessonId)}/answer`, { key: b.key, review: ctx.review, ...payload });
  if (ctx.onUpdate) ctx.onUpdate(r, b);
  return r;
}

function verdict(box, ok, text) {
  box.innerHTML = `<div class="verdict ${ok ? "ok" : "no"}">${ok ? "✓" : "✗"} ${text}</div>`;
}

function miniEditor(host, code, onRun, lang = "python") {
  if (!window.CodeMirror) {
    const ta = el("textarea", "answer code");
    ta.value = code;
    ta.rows = Math.min(24, code.split("\n").length + 1);
    ta.spellcheck = false;
    host.append(ta);
    return { get: () => ta.value, set: (v) => (ta.value = v) };
  }
  const cm = CodeMirror(host, {
    value: code,
    mode: LANGS[lang].mode,
    theme: editorTheme(),
    lineNumbers: true,
    indentUnit: 4,
    tabSize: 4,
    indentWithTabs: false,
    matchBrackets: true,
    viewportMargin: Infinity,
    extraKeys: {
      "Ctrl-Enter": onRun,
      "Cmd-Enter": onRun,
      Tab: (c) => (c.somethingSelected() ? c.indentSelection("add") : c.replaceSelection("    ", "end")),
      "Shift-Tab": (c) => c.indentSelection("subtract"),
      "Cmd-/": (c) => toggleComment(c, lang),
      "Ctrl-/": (c) => toggleComment(c, lang),
    },
  });
  setTimeout(() => cm.refresh(), 0);
  return { get: () => cm.getValue(), set: (v) => cm.setValue(v) };
}

// The same program in the language in use, folded up under a Python program of the lesson. It is the companion's
// program further down, where it can be run; the way there is left out while a prediction is still open.
function nativeBox(b) {
  if (!b.native) return null;
  const { lang, code, key } = b.native;
  const box = el("details", "native", `<summary>The same program in ${esc(LANGS[lang].name)}</summary>`);
  box.append(codeBox(code, lang));
  const go = el("button", "link native-go", `Go to the place where you can run it ↓`);
  go.onclick = () => {
    const target = document.querySelector(`#learn [data-key="${CSS.escape(key)}"]`);
    if (target) target.scrollIntoView({ block: "start" });
  };
  box.addEventListener("toggle", () => {
    const open = b.kind === "predict" && !box.closest(".resolved");
    go.hidden = open || !document.querySelector(`#learn [data-key="${CSS.escape(key)}"]`);
  });
  box.append(go);
  return box;
}

function runNode(b) {
  const native = b.lang && b.lang !== "python";
  const node = shell(b, native ? `${BLOCK_LABEL.run}: ${LANGS[b.lang].name}` : BLOCK_LABEL.run, `Change the code and run it again. ${native ? "It is compiled first, which takes a moment. " : ""}Nothing here is graded.`);
  const host = el("div", "mini-editor");
  // C++ programs get gym.hpp without showing it; a Rust program names what it uses
  const given = b.lang === "cpp" || (b.lang === "rust" && b.code.includes("use gym::")) ? givenLink(b.lang) : "";
  const actions = el("div", "lb-actions", `<button class="primary">Run</button><button class="link">Reset the code</button>${given}`);
  const out = el("pre", "run-out");
  out.hidden = true;
  const [runBtn, resetBtn] = actions.querySelectorAll("button");
  const run = async () => {
    runBtn.disabled = true;
    runBtn.textContent = "Running…";
    try {
      const r = await api("POST", "/api/learn/run", { code: ed.get(), lang: b.lang });
      out.hidden = false;
      out.className = "run-out" + (r.ok ? "" : " bad");
      out.textContent = r.timed_out ? `Stopped after ${Math.round(r.timeout_s)} s. Is there a loop that never ends?` : (r.stdout || "") + (r.error || "") || "(no output)";
    } catch (e) {
      toast(e.message, "error");
    } finally {
      runBtn.disabled = false;
      runBtn.textContent = "Run";
    }
  };
  const ed = miniEditor(host, b.code, run, b.lang);
  runBtn.onclick = run;
  resetBtn.onclick = () => {
    ed.set(b.code);
    out.hidden = true;
  };
  node.append(host, actions, out);
  if (b.native) node.append(nativeBox(b));
  return node;
}

function predictNode(b, ctx) {
  const node = shell(b, BLOCK_LABEL.predict, "Work it out in your head or on paper. The code cannot be run here.");
  node.append(mdBox(b.prompt), codeBox(b.code, b.lang));
  if (b.native) node.append(nativeBox(b));
  const ta = el("textarea", "answer code");
  ta.rows = 2;
  ta.spellcheck = false;
  ta.placeholder = "Type exactly what it prints";
  ta.setAttribute("aria-label", "Your prediction");
  const actions = el("div", "lb-actions", `<button class="primary">Check</button><button class="link" hidden>Show me the answer</button>`);
  const [checkBtn, revealBtn] = actions.querySelectorAll("button");
  const fb = el("div", "feedback");
  fb.setAttribute("aria-live", "polite");
  node.append(ta, actions, fb);

  const resolved = (r, mine) => {
    ta.disabled = true;
    actions.hidden = true;
    fb.innerHTML = "";
    if (mine !== undefined) verdict(fb, mine, mine ? "That is what it prints." : "Not this time. It prints:");
    if (mine !== true) {
      fb.append(el("div", "muted small", mine === undefined ? "It prints:" : ""));
      const out = el("pre", "run-out");
      out.textContent = r.expected;
      fb.append(out);
    }
    if (r.explain) fb.append(mdBox(r.explain, "md explainbox"));
  };
  const submit = async (payload) => {
    if ("answer" in payload && !payload.answer.trim()) {
      ta.focus();  // an empty box is not an attempt
      return;
    }
    checkBtn.disabled = true;
    try {
      const r = await sendAnswer(b, ctx, payload);
      setState(node, r.state);
      if (r.resolved) resolved(r, r.correct);
      else {
        verdict(fb, false, `Not yet. ${esc(r.hint || "Trace it line by line, writing down each variable.")}`);
        revealBtn.hidden = r.state.tries < 2;
      }
    } catch (e) {
      toast(e.message, "error");
    } finally {
      checkBtn.disabled = false;
    }
  };
  checkBtn.onclick = () => submit({ answer: ta.value });
  revealBtn.onclick = () => submit({ reveal: true });
  ta.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
      e.preventDefault();
      e.stopPropagation();
      submit({ answer: ta.value });
    }
  });
  setState(node, b.state);
  if (b.state && b.state.ok) resolved(b);
  else if (b.state) revealBtn.hidden = b.state.tries < 2;
  return node;
}

function quizNode(b, ctx) {
  const node = shell(b, BLOCK_LABEL[b.kind] || BLOCK_LABEL.quiz);
  node.append(mdBox(b.prompt));
  const list = el("div", "options");
  list.setAttribute("role", "group");
  const fbs = [];
  const buttons = b.options.map((text, i) => {
    const btn = el("button", "option", `<span class="omark"></span><span>${inlineMd(text)}</span>`);
    enhance(btn);
    const fb = el("div", "opt-feedback");
    fb.hidden = true;
    fbs.push(fb);
    list.append(btn, fb);
    btn.onclick = async () => {
      buttons.forEach((x) => (x.disabled = true));
      try {
        const r = await sendAnswer(b, ctx, { choice: i });
        setState(node, r.state);
        btn.classList.add(r.correct ? "right" : "wrong");
        fb.hidden = false;
        fb.innerHTML = inlineMd(r.feedback_for_choice);
        enhance(fb);
        if (r.resolved) finish(r);
      } catch (e) {
        toast(e.message, "error");
      } finally {
        if (!node.classList.contains("closed")) buttons.forEach((x) => (x.disabled = x.classList.contains("wrong")));
      }
    };
    return btn;
  });
  const after = el("div", "feedback");
  after.setAttribute("aria-live", "polite");
  node.append(list, after);

  const finish = (r) => {
    node.classList.add("closed");
    buttons.forEach((x, i) => {
      x.disabled = true;
      if (i === r.answer_index) x.classList.add("right");
      fbs[i].hidden = false;
      fbs[i].innerHTML = inlineMd(r.feedback[i]);
      enhance(fbs[i]);
    });
    if (r.explain) after.append(mdBox(r.explain, "md explainbox"));
  };
  setState(node, b.state);
  if (b.state && b.state.ok) finish(b);
  return node;
}

function arrangeNode(b, ctx) {
  const node = shell(b, BLOCK_LABEL.arrange, "Drag the lines, or use the arrows. Indentation is already right.");
  node.append(mdBox(b.prompt));
  const list = el("ol", "parsons");
  let dragged = null;
  const row = (line) => {
    const li = el("li", "pline");
    li.draggable = true;
    li.dataset.i = line.i;
    const code = el("code", "language-python");
    code.textContent = line.text;
    const pre = el("pre");
    pre.append(code);
    const moves = el("span", "moves", `<button aria-label="Move this line up" title="Move up">↑</button><button aria-label="Move this line down" title="Move down">↓</button>`);
    const [up, down] = moves.querySelectorAll("button");
    up.onclick = () => {
      if (li.previousElementSibling) list.insertBefore(li, li.previousElementSibling);
      up.focus();
    };
    down.onclick = () => {
      if (li.nextElementSibling) list.insertBefore(li.nextElementSibling, li);
      down.focus();
    };
    li.append(el("span", "grip", "⋮⋮"), pre, moves);
    li.addEventListener("dragstart", (e) => {
      dragged = li;
      li.classList.add("dragging");
      e.dataTransfer.effectAllowed = "move";
      e.dataTransfer.setData("text/plain", String(line.i));
    });
    li.addEventListener("dragend", () => {
      li.classList.remove("dragging");
      dragged = null;
    });
    li.addEventListener("dragover", (e) => {
      if (!dragged || dragged === li) return;
      e.preventDefault();
      const box = li.getBoundingClientRect();
      list.insertBefore(dragged, e.clientY < box.top + box.height / 2 ? li : li.nextElementSibling);
    });
    return li;
  };
  b.lines.forEach((line) => list.append(row(line)));
  enhance(list);
  const actions = el("div", "lb-actions", `<button class="primary">Check the order</button><button class="link" hidden>Show me the solution</button>`);
  const [checkBtn, revealBtn] = actions.querySelectorAll("button");
  const fb = el("div", "feedback");
  fb.setAttribute("aria-live", "polite");
  node.append(list, actions, fb);

  const resolved = (r, mine) => {
    list.hidden = true;
    actions.hidden = true;
    fb.innerHTML = "";
    if (mine !== undefined) verdict(fb, mine, mine ? "That order works." : "Here is one order that works:");
    fb.append(codeBox(r.solution.join("\n"), b.lang));
    if (r.explain) fb.append(mdBox(r.explain, "md explainbox"));
  };
  const submit = async (payload) => {
    checkBtn.disabled = true;
    try {
      const r = await sendAnswer(b, ctx, payload);
      setState(node, r.state);
      if (r.resolved) return resolved(r, r.correct);
      verdict(fb, false, "Not yet. In this order the program " + (r.error ? "stops with an error:" : "prints something else:"));
      const out = el("pre", "run-out bad");
      out.textContent = ((r.output || "") + (r.error || "")).trim() || "(nothing)";
      fb.append(out);
      if (!r.error && r.wanted) {
        fb.append(el("div", "muted small", "It should print:"));
        const want = el("pre", "run-out");
        want.textContent = r.wanted;
        fb.append(want);
      }
      revealBtn.hidden = r.state.tries < 3;
    } catch (e) {
      toast(e.message, "error");
    } finally {
      checkBtn.disabled = false;
    }
  };
  checkBtn.onclick = () => submit({ order: [...list.children].map((li) => Number(li.dataset.i)) });
  revealBtn.onclick = () => submit({ reveal: true });
  setState(node, b.state);
  if (b.state && b.state.ok) resolved(b);
  else if (b.state) revealBtn.hidden = b.state.tries < 3;
  return node;
}

function explainNode(b, ctx) {
  const node = shell(b, BLOCK_LABEL.explain, "Putting it in your own words is what makes it stay.");
  node.append(mdBox(b.prompt));
  const ta = el("textarea", "answer");
  ta.rows = 3;
  ta.placeholder = "Type your answer, or say it out loud";
  ta.setAttribute("aria-label", "Your explanation");
  const actions = el("div", "lb-actions", `<button class="primary">Compare with a model answer</button>`);
  const fb = el("div", "feedback");
  fb.setAttribute("aria-live", "polite");
  node.append(ta, actions, fb);

  const showModel = (model) => {
    actions.hidden = true;
    fb.innerHTML = `<div class="muted small">A model answer:</div>`;
    fb.append(mdBox(model, "md explainbox"));
  };
  actions.querySelector("button").onclick = async () => {
    try {
      const r = await sendAnswer(b, { ...ctx, onUpdate: null }, { reveal: true });
      showModel(r.model);
      const grade = el("div", "lb-actions", `<span>Did you make the same point?</span><button data-ok="1">Yes</button><button data-ok="0">Not quite</button>`);
      grade.querySelectorAll("button").forEach(
        (btn) =>
          (btn.onclick = async () => {
            try {
              const g = await sendAnswer(b, ctx, { self_ok: btn.dataset.ok === "1" });
              setState(node, g.state);
              ta.disabled = true;
              grade.remove();
            } catch (e) {
              toast(e.message, "error");
            }
          }),
      );
      fb.append(grade);
    } catch (e) {
      toast(e.message, "error");
    }
  };
  setState(node, b.state);
  if (b.state && b.state.ok) {
    ta.disabled = true;
    showModel(b.model);
  }
  return node;
}

function exerciseNode(b) {
  const label = { complete: "Complete the missing lines", build: "Build it, step by step" }[b.role] || "Write it yourself";
  const note = { complete: "A warm-up: most of the code is given.", build: "One file, one step at a time. The tests say which steps stand." }[b.role] || "Counts towards finishing the lesson.";
  const node = shell({ kind: "exercise" }, label, note);
  node.querySelector(".lb-state").innerHTML = b.passed ? `<span class="ok">✓ passed</span>` : b.status === "progress" ? `<span class="muted">in progress</span>` : "";
  node.classList.toggle("resolved", b.passed);
  const elsewhere = b.passed && b.status !== "solved" ? ` · passed in ${esc(b.passed_in.join(" and "))}` : "";
  node.append(el("div", "ex-line", `<b>${esc(b.title)}</b>${b.lang && b.lang !== "python" ? ` <span class="chip">${esc(LANGS[b.lang].name)}</span>` : ""} <span class="muted small">about ${b.minutes} min · no clock${elsewhere}</span>`));
  if (b.text) node.append(mdBox(b.text));
  if (b.steps && b.steps.length) node.append(el("div", "", labStepsHtml(b.steps)));
  node.append(
    el("div", "lb-actions", `<a class="button${b.passed ? "" : " primary"}" href="#${esc(b.id)}">${b.passed ? "Open it again" : b.status === "progress" ? "Continue in the editor" : "Open in the editor"}</a>`),
  );
  return node;
}

// The steps of a build-it lab with what the last test run said about each (also used by the editor's results).
function labStepsHtml(steps) {
  const mark = { pass: "✓", fail: "✗" };
  const items = steps.map((x) => `<li class="${x.outcome || "todo"}"><span class="mark">${mark[x.outcome] || "○"}</span> <span>${inlineMd(x.title)}</span></li>`);
  const done = steps.filter((x) => x.outcome === "pass").length;
  const tested = steps.some((x) => x.outcome);
  return `<ol class="lab-steps">${items.join("")}</ol><div class="muted small">${tested ? `${done} of ${steps.length} steps pass in your last test run.` : "Run the tests after each step: they are grouped by step."}</div>`;
}

// ----------------------------------------------------------------------------- step-through view
// The server records the run (gymlib/tracer.py) and sends every step: the line about to run, the call stack with
// each variable encoded for drawing, and a sentence on what the step before did. A step with `ask` is a stop:
// the learner predicts a value before the view moves on (graded by /api/learn/trace/check).

const SEQ_KINDS = new Set(["list", "tuple", "deque"]);
const KIND_NAME = { list: "list", tuple: "tuple", deque: "deque", dict: "dict", set: "set", str: "str", array: "array" };
const clip = (text, n) => (text.length > n ? text.slice(0, n - 1) + "…" : text);

let OBJS = {}; // the objects of the step being drawn: {id: {cls, r, v, fields, pos}}

// A node as short text: the value it shows, or the name of its class.
const objText = (id) => (OBJS[id] ? OBJS[id].v || OBJS[id].cls : "object");

// The number of an array cell: a float keeps its point (`3.`), so that it can be told from an integer.
function numText(e) {
  if (e.t !== "float") return e.t === "bool" ? (e.r === "True" ? "T" : "F") : e.r;
  const x = Number(e.r);
  if (!Number.isFinite(x)) return e.r.replace("inf", "∞");
  if (Number.isInteger(x) && Math.abs(x) < 1e6) return `${x}.`;
  return String(Number(x.toPrecision(3)));
}

const floaty = (e) => /float|half|double/.test(e.dtype);
const shapeText = (e) => `(${e.shape.join(", ")}${e.shape.length === 1 ? "," : ""})`;
const zeroDim = (e) => numText({ t: floaty(e) ? "float" : e.dtype === "bool" ? "bool" : "int", r: e.r });

function valueText(e) {
  if (!e) return "?";
  if (e.t === "ref") return objText(e.id);
  if (e.t === "array") {
    if (!e.shape.length) return zeroDim(e);
    if (e.items && e.shape.length === 1 && e.n <= 6) return `[${e.items.map(numText).join(", ")}]`;
    return `${e.lib === "torch" ? "tensor" : "array"} ${shapeText(e)}`;
  }
  if (!e.items) return e.r;
  const more = e.n > e.items.length ? ", …" : "";
  if (e.t === "dict") {
    const body = "{" + e.items.map(([k, v]) => `${valueText(k)}: ${valueText(v)}`).join(", ") + more + "}";
    return e.label && e.label !== "defaultdict" && e.label !== "OrderedDict" ? `${e.label}(${body})` : body;
  }
  if (e.t === "set") return e.items.length ? "{" + e.items.map(valueText).join(", ") + more + "}" : "set()";
  const inner = e.items.map(valueText).join(", ") + more;
  if (e.t === "tuple") return `(${inner}${e.items.length === 1 ? "," : ""})`;
  return e.t === "deque" ? `deque([${inner}])` : `[${inner}]`;
}

// A list, tuple, deque or string as a row of cells, with index numbers above and position markers below.
function seqRow(cells, total, o) {
  const row = el("div", "seq");
  const cols = [];
  if (o.marks.some((m) => m.at === -1)) cols.push({ idx: -1, ghost: true });
  cells.forEach((cell, idx) => cols.push({ idx, cell }));
  if (total > cells.length) cols.push({ more: true });
  else if (o.marks.some((m) => m.at === total)) cols.push({ idx: total, ghost: true });
  if (!cells.length && !cols.length) {
    row.append(el("div", "seq-empty", "empty"));
    return row;
  }
  for (const col of cols) {
    const c = el("div", "seq-col");
    if (o.labels) c.append(el("div", "seq-lab", col.more || col.ghost ? "" : esc(o.labels[col.idx] || "")));
    if (!o.plain) c.append(el("div", "seq-idx", col.more ? "" : String(col.idx)));
    let cls = "seq-cell";
    let text = "";
    if (col.more) {
      cls += " ghost";
      text = "…";
    } else if (col.ghost) cls += " ghost";
    else {
      text = o.chars ? (col.cell.r === " " ? "␣" : col.cell.r) : clip(valueText(col.cell), 14);
      if (o.prev && o.prev[col.idx] !== JSON.stringify(col.cell)) cls += " chg";
      if (o.span) cls += col.idx >= o.span.from && col.idx <= o.span.to ? " in" : " out";
      if (col.cell.t === "ref") cls += " ref";
      if (o.io) for (const k of ["rd", "wr", "src"]) if (o.io[k].has(String(col.idx))) cls += ` ${k}`;
      (o.shades || []).forEach((set, k) => set.has(String(col.idx)) && (cls += ` in${k}`));
    }
    const target = o.pick && col.cell && !col.more ? { cell: [o.name, col.idx] } : null;
    const box = target ? pickable(el("button", cls), target, o.pick, `${o.name}[${col.idx}], value ${text}`) : el("div", cls);
    box.textContent = text;
    if (target) addBadge(box, target, o.pick);
    c.append(box);
    const names = o.marks.filter((m) => m.at === col.idx).map((m) => m.name);
    const mark = el("div", "seq-mark" + (names.length ? " on" : ""));
    if (names.length) mark.innerHTML = `<span class="arrow">↑</span>${names.map((n) => `<span>${esc(n)}</span>`).join("")}`;
    c.append(mark);
    row.append(c);
  }
  return row;
}

function pairsBox(e, prev) {
  const box = el("div", "pairs");
  if (!e.items.length) box.append(el("span", "seq-empty", "empty"));
  const before = prev && prev.t === "dict" ? new Map(prev.items.map(([k, v]) => [JSON.stringify(k), JSON.stringify(v)])) : null;
  for (const [k, v] of e.items) {
    const changed = before && before.get(JSON.stringify(k)) !== JSON.stringify(v);
    const pair = el("div", "pair" + (changed ? " chg" : ""));
    pair.append(el("span", "pk", esc(clip(valueText(k), 16))), el("span", "arrow", "→"), el("span", "pv", esc(clip(valueText(v), 26))));
    box.append(pair);
  }
  if (e.n > e.items.length) box.append(el("span", "muted small", `and ${e.n - e.items.length} more`));
  return box;
}

function bagBox(e, prev) {
  const box = el("div", "bag");
  if (!e.items.length) box.append(el("span", "seq-empty", "empty"));
  const before = prev && prev.t === "set" ? new Set(prev.items.map((x) => JSON.stringify(x))) : null;
  for (const x of e.items) {
    const item = el("span", "bag-item" + (before && !before.has(JSON.stringify(x)) ? " chg" : ""));
    item.textContent = clip(valueText(x), 16);
    box.append(item);
  }
  if (e.n > e.items.length) box.append(el("span", "muted small", `and ${e.n - e.items.length} more`));
  return box;
}

// "row,column" (or "index") of every cell that is true in an array of booleans.
function trueCells(e, at = []) {
  if (!e.items) return e.r === "True" ? [at.join(",")] : [];
  return e.items.flatMap((x, i) => trueCells(x, [...at, i]));
}

// shade=x[mask]: the cells of x where the array of booleans `mask`, of the same shape, is true.
function maskShades(name, e, frame, T) {
  return ((T.shade && T.shade[name]) || []).slice(0, 2).flatMap((n) => {
    const m = frame.get(n);
    if (!m || m.t !== "array" || m.dtype !== "bool" || String(m.shape) !== String(e.shape) || !m.items) return [];
    return [{ cells: new Set(trueCells(m)), text: `${n} is true` }];
  });
}

// An array or a tensor: one axis as a row of cells, two as a grid, three or four as grids with a name each.
function arrayBox(name, e, prev, frame, T) {
  const box = el("div", "abox");
  const was = prev && prev.t === "array" ? prev : null;
  const old = was && was.items && String(was.shape) === String(e.shape) ? was : null;
  const shades = maskShades(name, e, frame, T);
  if (!e.shape.length) {
    const node = el("span", "scalar" + (was && was.r !== e.r ? " chg" : ""));
    node.textContent = zeroDim(e);
    box.append(node);
  } else if (!e.items) box.append(el("span", "seq-empty", `shape ${esc(shapeText(e))}, values not shown`));
  else if (!e.shape.every(Boolean)) box.append(el("span", "seq-empty", "empty"));
  else if (e.shape.length === 1) {
    const isTable = (T.table || []).includes(name);
    const total = e.n;
    const names = (T.pointers[name] || []).filter((n) => !T.hide.includes(n));
    const span = T.spans.find((sp) => sp.seq === name && sp.from in frame.ints && sp.to in frame.ints);
    const labelName = ((T.labels && T.labels[name]) || [])[0];
    const cells = (list) => list.map((x) => ({ t: x.t, r: numText(x) }));
    box.append(
      seqRow(cells(e.items), total, {
        marks: names.filter((n) => n in frame.ints && frame.ints[n] >= 0 && frame.ints[n] <= total).map((n) => ({ name: n, at: frame.ints[n] })),
        prev: old ? cells(old.items).map((x) => JSON.stringify(x)) : null,
        span: span ? { from: frame.ints[span.from], to: frame.ints[span.to] - (span.inclusive ? 0 : 1) } : null,
        name,
        pick: T.pick,
        io: isTable ? cellIo(name, T) : null,
        labels: labelName ? labelsFor(frame.get(labelName), total) : null,
        shades: shades.map((s) => s.cells),
      }),
    );
    const key = shades.map((s, k) => ({ cls: `in${k}`, text: s.text }));
    if (isTable && !T.pick && !T.ioKey) {
      T.ioKey = true;
      key.push(...IO_LEGEND);
    }
    if (key.length) box.append(legend(key));
  } else {
    const deep = e.shape.length > 2;
    const wrap = el("div", deep ? "astack" : "");
    const quiet = deep ? { ...T, ioKey: true } : T; // one legend under all the grids, not one inside the first
    const walk = (x, y, at) => {
      if (at.length < e.shape.length - 2) return x.items.forEach((inner, i) => walk(inner, y ? y.items[i] : null, [...at, i]));
      const one = el("div", "ablock");
      if (at.length) one.append(el("div", "alabel", `${esc(name)}[${at.join(", ")}]`));
      one.append(gridBox(name, x.items.map((r) => r.items), null, frame, quiet, { at, old: y ? y.items.map((r) => r.items) : null, shades }));
      wrap.append(one);
    };
    walk(e, old, []);
    box.append(wrap);
    const key = deep ? shades.map((s, k) => ({ cls: `in${k}`, text: s.text })) : [];
    if (deep && (T.table || []).includes(name) && !T.pick && !T.ioKey) {
      T.ioKey = true;
      key.push(...IO_LEGEND);
    }
    if (key.length) box.append(legend(key));
  }
  if (e.g) {
    const line = el("div", "agrad");
    line.append(el("span", "alabel", `${esc(name)}.grad`));
    line.append(arrayBox(`${name}.grad`, e.g, was ? was.g || null : null, frame, { ...T, pointers: {}, spans: [], shade: {}, labels: {}, table: [], cells: {}, pick: null }));
    box.append(line);
  }
  return box;
}

// One variable of one frame. `frame.ints` holds the frame's integer variables, `T` the options of the trace.
function valueNode(name, e, prev, frame, T) {
  if (e.t === "array") return arrayBox(name, e, prev, frame, T);
  const isSeq = SEQ_KINDS.has(e.t);
  const rows = (T.grid || []).includes(name) ? gridRows(e) : null;
  if (rows) return gridBox(name, rows, prev, frame, T);
  if (T.graph && T.graph[name] && graphEdges(e)) return adjBox(name, e, prev, frame, T);
  if ((T.intervals || []).includes(name) && isIntervals(e)) return intervalsBox(name, e, prev, frame, T);
  const names = [...(T.pointers[name] || [])];
  const span = T.spans.find((sp) => sp.seq === name && sp.from in frame.ints && sp.to in frame.ints);
  T.spans.filter((sp) => sp.seq === name).forEach((sp) => [sp.from, sp.to].forEach((n) => names.includes(n) || names.push(n)));
  // hide= removes a variable's marker too: a window length such as k in nums[:k] is not a position to watch
  for (const hidden of T.hide) if (names.includes(hidden)) names.splice(names.indexOf(hidden), 1);
  if (isSeq || (e.t === "str" && (names.length || span))) {
    const total = e.n;
    const marks = names.filter((n) => n in frame.ints && frame.ints[n] >= -1 && frame.ints[n] <= total).map((n) => ({ name: n, at: frame.ints[n] }));
    if (T.stack.includes(name) && total) marks.push({ name: "top", at: total - 1 });
    if (T.queue.includes(name) && total) marks.push({ name: "front", at: 0 }, { name: "back", at: total - 1 });
    const chars = e.t === "str";
    const cells = chars ? [...e.s].map((ch) => ({ t: "str", r: ch })) : e.items;
    // A list of short lists is drawn as rows, so that rows which are one and the same list can be pointed out.
    if (isSeq && cells.length && cells.length <= 8 && cells.every((c) => SEQ_KINDS.has(c.t) && c.n <= 12) && !marks.length && !span) {
      const grid = el("div", "rows");
      const firstRow = {};
      cells.forEach((rowCell, i) => {
        const line = el("div", "rows-line");
        line.append(el("span", "seq-idx", String(i)));
        const before = prev && prev.items && prev.items[i] && prev.items[i].items ? prev.items[i].items.map((x) => JSON.stringify(x)) : null;
        line.append(seqRow(rowCell.items, rowCell.n, { marks: [], prev: before, plain: true }));
        if (rowCell.id !== undefined && rowCell.id in firstRow) line.append(el("span", "same", `the same list as row ${firstRow[rowCell.id]}`));
        else if (rowCell.id !== undefined) firstRow[rowCell.id] = i;
        grid.append(line);
      });
      return grid;
    }
    const before = prev && (prev.items || prev.s !== undefined) ? (chars ? [...(prev.s || "")].map((ch) => JSON.stringify({ t: "str", r: ch })) : (prev.items || []).map((x) => JSON.stringify(x))) : null;
    const isTable = (T.table || []).includes(name) && !chars;
    const labelName = isTable ? ((T.labels && T.labels[name]) || [])[0] : null;
    const row = seqRow(cells, total, {
      marks,
      prev: before,
      chars,
      span: span ? { from: frame.ints[span.from], to: frame.ints[span.to] - (span.inclusive ? 0 : 1) } : null,
      name,
      pick: e.t === "list" ? T.pick : null,
      io: isTable ? cellIo(name, T) : null,
      labels: labelName ? labelsFor(frame.get(labelName), total) : null,
    });
    if (isTable && !T.pick && !T.ioKey) {
      T.ioKey = true;
      const box = el("div", "tablebox");
      box.append(row, legend(IO_LEGEND));
      return box;
    }
    const asForest = (T.forest || []).includes(name) && e.t === "list" && cells.length && total === cells.length;
    const asHeap = (T.heap || []).includes(name) && e.t === "list" && cells.length && total === cells.length;
    if (!asForest && !asHeap) return row;
    const both = el("div", "heap-both");
    both.append(row, asForest ? forestTree(name, cells, marks, before, frame, T) : heapTree(name, cells, marks, before, T));
    return both;
  }
  if (e.t === "dict") return pairsBox(e, prev);
  if (e.t === "set") return bagBox(e, prev);
  const node = el("span", "scalar" + (e.t === "ref" ? " ref" : "") + (prev && JSON.stringify(prev) !== JSON.stringify(e) ? " chg" : ""));
  node.textContent = e.t === "ref" ? `→ ${objText(e.id)}` : e.r;
  if (e.t === "ref" && OBJS[e.id]) node.title = OBJS[e.id].r;
  return node;
}

// What stands under a variable's name: its type, and for an array its shape and dtype.
function kindNote(e) {
  if (!KIND_NAME[e.t] || e.t === "str") return "";
  if (e.t !== "array") return `<span class="kind">${esc(e.label || KIND_NAME[e.t])}</span>`;
  const more = e.fn ? `from ${e.fn}` : e.grad ? "requires grad" : "";
  return `<span class="kind">${e.lib === "torch" ? "tensor" : "array"} <b>${esc(shapeText(e))}</b></span><span class="kind">${esc(e.dtype)}</span>${more ? `<span class="kind">${esc(more)}</span>` : ""}`;
}

function frameNode(f, index, step, prevStep, T, owners) {
  const active = index === step.frames.length - 1;
  const box = el("section", "tframe" + (active ? " active" : ""));
  const title = f.name === "<module>" ? "the program" : `function ${f.name}`;
  const role = step.frames.length < 2 ? "" : active ? "running" : `waiting at line ${f.line} for ${step.frames[index + 1].name} to return`;
  box.append(el("div", "tframe-title", `${esc(title)}${role ? ` <span class="chip">${esc(role)}</span>` : ""}`));
  const pf = prevStep && prevStep.frames[index] && prevStep.frames[index].name === f.name ? prevStep.frames[index] : null;
  const before = pf ? Object.fromEntries(pf.vars) : null;
  // another variable of this function, or of the program around it (the collection that shade= names, say)
  const frame = { ints: {}, get: (n) => varOf(step, index, n) };
  f.vars.forEach(([name, e]) => {
    if (e.t === "int") frame.ints[name] = Number(e.r);
  });
  const rows = {};
  let shown = 0;
  for (const [name, e] of f.vars) {
    if (T.hide.includes(name)) continue;
    const owner = e.id !== undefined && e.t !== "ref" ? owners[e.id] : undefined;
    if (owner && owner.frame === index && rows[owner.name]) {
      // a second name for an object of this frame: add the name to that object's row
      rows[owner.name].querySelector(".var-name").append(el("div", "alias", `<b>${esc(name)}</b><span class="same">the same ${KIND_NAME[e.t] || "object"}</span>`));
      continue;
    }
    const row = el("div", "var");
    const label = el("div", "var-name", `<b>${esc(name)}</b>${kindNote(e)}`);
    const val = el("div", "var-val");
    val.append(valueNode(name, e, before ? before[name] || null : null, frame, T));
    if (val.querySelector(".seq") && !val.querySelector(".rows")) row.classList.add("has-seq");
    if (before && !(name in before)) row.classList.add("fresh");
    if (owner && owner.frame !== index) {
      const where = step.frames[owner.frame].name === "<module>" ? "the program" : step.frames[owner.frame].name;
      val.append(el("div", "same", `the same ${KIND_NAME[e.t] || "object"} as <b>${esc(owner.name)}</b> in ${esc(where)}`));
    }
    if (e.id !== undefined && e.t !== "ref" && !owner) owners[e.id] = { frame: index, name };
    if (e.t === "array" && e.shape.length && !owner) {
      const first = T.memory[e.mem]; // a view: another array whose cells are the same places in memory
      if (first && first.id !== e.id) val.append(el("div", "same", `shares its memory with <b>${esc(first.name)}</b>`));
      else T.memory[e.mem] = { name, id: e.id };
    }
    row.append(label, val);
    rows[name] = row;
    box.append(row);
    shown += 1;
  }
  if (f.ret) {
    const row = el("div", "var ret");
    row.append(el("div", "var-name", "<b>returns</b>"));
    const val = el("div", "var-val");
    const node = el("span", "scalar chg");
    node.textContent = valueText(f.ret);
    val.append(node);
    row.append(val);
    box.append(row);
  } else if (!shown) box.append(el("div", "muted small", "no variables yet"));
  return box;
}

// An earlier call of the function that is running now (recursion): one line, so that the stack stays readable.
function compactFrame(f, step, index) {
  const box = el("section", "tframe compact");
  const vars = f.vars.map(([name, e]) => `<span class="cv"><b>${esc(name)}</b> ${esc(clip(valueText(e), 18))}</span>`).join("");
  box.innerHTML = `<span class="tframe-title">${esc(f.name)}</span> ${vars || `<span class="muted small">no variables</span>`}
    <span class="chip">waiting at line ${f.line}</span>`;
  box.setAttribute("aria-label", `An earlier call of ${f.name}, waiting at line ${f.line}`);
  return box;
}

// ----------------------------------------------------------------------------- drawings of objects
// Linked nodes (objects with a `next` field) stand still while their arrows move: the recorder gives each one a
// place for the whole run. Tree nodes (`left` and `right`) are laid out anew at every step, each in its own
// column, so that left and right can be told apart. Everything else is a small card of fields.

const G = { w: 46, wide: 64, gap: 22, row: 78, top: 26, h: 30, ux: 38, uy: 58 };
const svgEsc = (n) => Math.round(n * 10) / 10;
const targetKey = (t) => (t.cell ? `c${JSON.stringify(t.cell)}` : t.obj !== undefined ? `o${t.obj}` : "none");
const targetOf = (key) => (key === "none" ? { none: true } : key[0] === "o" ? { obj: Number(key.slice(1)) } : { cell: JSON.parse(key.slice(1)) });

// Make an element one of the things a by-hand exercise lets the learner click.
function pickable(node, target, pick, label) {
  node.type = "button";
  node.classList.add("pickable");
  if (pick.selected.includes(targetKey(target))) node.classList.add("sel");
  node.dataset.target = targetKey(target); // tooling_tests/test_frontend.py finds the things to click by this
  node.setAttribute("aria-label", label);
  node.onclick = (ev) => {
    ev.preventDefault();
    pick.on(target);
  };
  return node;
}

function addBadge(node, target, pick) {
  const n = pick.badges.get(targetKey(target));
  if (n) node.append(el("span", "pick-no", String(n)));
}

// nodes: [{key, x, y, w, h, node (element), marks: [{name, dim}]}], edges: [{d (svg path), cls, head}]
function graphBox(nodes, edges, label) {
  const width = Math.max(...nodes.map((n) => n.x + n.w)) + 10;
  // The names under a node are centred under it, but never so far left that they are cut off. Where the names of
  // two neighbours would run into each other, the second set goes one line lower, so that it stays clear which
  // names belong to which node.
  const ends = new Map(); // the y of a row of nodes -> where the names on its two lines end
  for (const n of nodes.filter((m) => m.marks.length).sort((a, b) => a.y - b.y || a.x - b.x)) {
    const half = (n.marks.reduce((sum, m) => sum + m.name.length + 1, 1) * 6.7 + 8) / 2;
    const line = ends.get(n.y + n.h) || [-Infinity, -Infinity];
    n.markAt = Math.max(n.x + n.w / 2, half);
    n.markLine = n.markAt - half >= line[0] + 2 ? 0 : 1;
    line[n.markLine] = n.markAt + half;
    ends.set(n.y + n.h, line);
  }
  const lines = (n) => (n.marks.length ? 1 + (n.marks.length > 3) + n.markLine : 0);
  const height = Math.max(...nodes.map((n) => n.y + n.h + 14 + 13 * Math.min(3, lines(n)))) + 4;
  const box = el("div", "graph");
  box.style.width = `${width}px`;
  box.style.height = `${height}px`;
  box.setAttribute("role", "group");
  box.setAttribute("aria-label", label);
  const paths = edges.map((e) => `<path class="${e.cls || ""}" d="${e.d}"${e.head ? ` marker-end="url(#gh-${e.cls && e.cls.includes("chg") ? "chg" : "std"})"` : ""}/>`).join("");
  box.innerHTML = `<svg width="${width}" height="${height}" aria-hidden="true"><defs>
    <marker id="gh-std" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path class="gh" d="M0,0.5 L8,4 L0,7.5 z"/></marker>
    <marker id="gh-chg" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path class="gh chg" d="M0,0.5 L8,4 L0,7.5 z"/></marker>
    </defs>${paths}</svg>`;
  for (const n of nodes) {
    n.node.style.left = `${n.x}px`;
    n.node.style.top = `${n.y}px`;
    n.node.style.width = `${n.w}px`;
    n.node.style.height = `${n.h}px`;
    box.append(n.node);
    if (n.marks.length) {
      const mark = el("div", "gmark");
      mark.style.left = `${n.markAt}px`;
      mark.style.top = `${n.y + n.h + 13 * n.markLine}px`;
      mark.innerHTML = `<span class="arrow">↑</span>` + n.marks.map((m) => `<span class="${m.dim ? "dim" : ""}">${esc(m.name)}</span>`).join(" ");
      box.append(mark);
    }
  }
  return box;
}

// A drawing that is a little too wide for its place is shown smaller, so that all of it is seen at once. One
// that is much too wide keeps its size and scrolls sideways, with the node that matters now in sight.
function fitDrawing(panel, least = 0.8) {
  if (!panel || !panel.clientWidth) return;
  const style = getComputedStyle(panel);
  const room = panel.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
  for (const graph of panel.querySelectorAll(".graph")) {
    graph.style.zoom = "";
    if (graph.offsetWidth > room && room > 0) graph.style.zoom = String(Math.max(least, room / graph.offsetWidth));
  }
  const here = panel.querySelector(".gnode.here") || panel.querySelector(".gnode.chg");
  if (!here) return;
  const left = here.getBoundingClientRect().left - panel.getBoundingClientRect().left + panel.scrollLeft;
  const width = here.getBoundingClientRect().width;
  panel.scrollLeft = left + width + 12 <= panel.clientWidth ? 0 : Math.max(0, left + width / 2 - panel.clientWidth / 2);
}

const fieldOf = (o, name) => {
  const pair = o.fields.find(([n]) => n === name);
  return pair ? pair[1] : undefined;
};
const isChainNode = (o) => Boolean(o.pos);
const isTreeNode = (o) => !o.pos && fieldOf(o, "left") !== undefined && fieldOf(o, "right") !== undefined;
// The children of a node that keeps them in a field `children`: a dict from a key to a node (a trie) or a list.
const kidLinks = (o) => {
  const kids = fieldOf(o, "children");
  if (!kids || !kids.items) return null;
  if (kids.t === "dict") return kids.items.filter(([, v]) => v.t === "ref" && OBJS[v.id]).map(([k, v]) => ({ label: cellText(k), id: String(v.id) }));
  return kids.items.filter((x) => x.t === "ref" && OBJS[x.id]).map((x) => ({ label: "", id: String(x.id) }));
};
const isKidsNode = (o) => !o.pos && !isTreeNode(o) && kidLinks(o) !== null;
const isDrawnNode = (o) => isChainNode(o) || isTreeNode(o) || isKidsNode(o);

// Which names point at which object: the running function's variables are bright, those of waiting functions
// dim. A field of a record that points at a node (the `head` of a list object, the `root` of a tree object)
// labels that node too.
function refMarks(step) {
  const marks = {};
  const last = step.frames.length - 1;
  step.frames.forEach((f, index) => {
    for (const [name, e] of f.vars) {
      if (e.t !== "ref") continue;
      const list = (marks[e.id] = marks[e.id] || []);
      const have = list.find((m) => m.name === name);
      if (have) have.dim = have.dim && index !== last;
      else list.push({ name, dim: index !== last });
    }
  });
  for (const o of Object.values(OBJS)) {
    if (isDrawnNode(o)) continue;
    for (const [name, e] of o.fields) {
      const to = e.t === "ref" ? OBJS[e.id] : null;
      if (!to || !isDrawnNode(to)) continue;
      const list = (marks[e.id] = marks[e.id] || []);
      if (!list.some((m) => m.name === name)) list.push({ name, dim: false, field: true });
    }
  }
  return marks;
}
const linkOf = (o, name) => {
  const e = fieldOf(o, name);
  return e && e.t === "ref" && OBJS[e.id] ? e.id : null;
};

function chainBox(ids, marks, prevObjs, T) {
  const nodes = [];
  const edges = [];
  const at = {};
  const double = ids.some((id) => fieldOf(OBJS[id], "prev") !== undefined);
  const w = double ? G.wide : G.w;
  for (const id of ids) {
    const o = OBJS[id];
    const before = prevObjs && prevObjs[id];
    const node = el("div", "gnode chain" + (before ? "" : " fresh"));
    const valChanged = before && before.v !== o.v;
    const next = fieldOf(o, "next");
    const cell = (name) => {
      const e = fieldOf(o, name);
      const none = !e || e.t !== "ref";
      return `<span class="gptr${none ? " none" : ""}" title="${esc(name)}${none ? " is None" : ""}">${none ? "∅" : "•"}</span>`;
    };
    node.innerHTML = `${double ? cell("prev") : ""}<span class="gval${valChanged ? " chg" : ""}">${esc(clip(o.v || o.cls, 6))}</span>${next !== undefined ? cell("next") : ""}`;
    node.title = o.r;
    const n = { key: id, x: o.pos[0] * (w + G.gap) + 4, y: o.pos[1] * G.row + G.top, w, h: G.h, node, marks: marks[id] || [] };
    if (T.pick) {
      const target = { obj: Number(id) };
      const btn = pickable(el("button", node.className), target, T.pick, o.r);
      btn.innerHTML = node.innerHTML;
      btn.title = o.r;
      addBadge(btn, target, T.pick);
      n.node = btn;
    }
    at[id] = n;
    nodes.push(n);
  }
  const arrow = (a, b, field) => {
    const back = field === "prev";
    const before = prevObjs && prevObjs[a.key] ? linkOf({ fields: prevObjs[a.key].fields }, field) : undefined;
    const cls = (back ? "prev" : "next") + (prevObjs && String(before) !== String(b.key) ? " chg" : "");
    const sx = back ? a.x + 9 : a.x + a.w - 9;
    const cy = a.y + a.h / 2;
    const off = double ? (back ? 6 : -6) : 0;
    const sameRow = a.y === b.y;
    let d;
    if (sameRow && !back && Math.abs(b.x - (a.x + a.w) - G.gap) < 2) d = `M${sx},${cy + off} L${b.x - 1},${cy + off}`;
    else if (sameRow && back && Math.abs(a.x - (b.x + b.w) - G.gap) < 2) d = `M${sx},${cy + off} L${b.x + b.w + 1},${cy + off}`;
    else if (sameRow || a.key === b.key) {
      const tx = b.x + b.w / 2 + (a.key === b.key ? -8 : 0);
      const lift = Math.min(G.top - 3, 12 + Math.abs(tx - sx) * 0.07);
      d = `M${sx},${a.y} Q${svgEsc((sx + tx) / 2)},${svgEsc(a.y - lift * 2)} ${tx},${b.y - 1}`;
    } else {
      // another row: a straight line to the nearest edge of the box
      const tx = b.x + b.w / 2;
      const ty = b.y > a.y ? b.y - 1 : b.y + b.h + 1;
      d = `M${sx},${b.y > a.y ? a.y + a.h : a.y} L${tx},${ty}`;
    }
    edges.push({ d, cls, head: true });
  };
  for (const id of ids) {
    for (const field of ["next", "prev"]) {
      const to = linkOf(OBJS[id], field);
      if (to !== null && at[to]) arrow(at[id], at[to], field);
    }
  }
  return graphBox(nodes, edges, "Linked nodes. The sentence below the code says what changed.");
}

// Columns for a binary tree: every node gets the column of its place in the in-order walk.
function binaryLayout(roots, kids) {
  const place = {};
  let col = 0;
  const walk = (id, depth, seen) => {
    if (id === null || id === undefined || seen.has(id) || place[id]) return;
    seen.add(id);
    const [left, right] = kids(id);
    walk(left, depth + 1, seen);
    place[id] = { col: col++, depth };
    walk(right, depth + 1, seen);
  };
  roots.forEach((r) => {
    walk(r, 0, new Set());
    col += 0.6; // a gap between two separate trees
  });
  return place;
}

function treeBox(ids, marks, prevObjs, T) {
  const inTree = new Set(ids.map(String));
  const kids = (id) => ["left", "right"].map((name) => {
    const to = linkOf(OBJS[id], name);
    return to !== null && inTree.has(String(to)) ? to : null;
  });
  const children = new Set(ids.flatMap((id) => kids(id)).filter((x) => x !== null).map(String));
  const roots = ids.filter((id) => !children.has(String(id)));
  const place = binaryLayout(roots.length ? roots : ids.slice(0, 1), kids);
  const nodes = [];
  const edges = [];
  const at = {};
  for (const id of ids) {
    if (!place[id]) continue;
    const o = OBJS[id];
    const before = prevObjs && prevObjs[id];
    const text = clip(o.v || o.cls, 5);
    const cls = "gnode tree" + (before ? (before.v !== o.v ? " chg" : "") : " fresh") + ((marks[id] || []).some((m) => !m.dim && !m.field) ? " here" : (marks[id] || []).some((m) => !m.field) ? " path" : "");
    const w = Math.max(30, 14 + 8 * text.length);
    let node = el("div", cls);
    if (T.pick) node = pickable(el("button", cls), { obj: Number(id) }, T.pick, o.r);
    node.textContent = text;
    node.title = o.r;
    if (T.pick) addBadge(node, { obj: Number(id) }, T.pick);
    const n = { key: id, x: place[id].col * G.ux + 4 + (G.ux - w) / 2, y: place[id].depth * G.uy + 4, w, h: G.h, node, marks: marks[id] || [] };
    at[id] = n;
    nodes.push(n);
  }
  for (const id of ids) {
    if (!at[id]) continue;
    ["left", "right"].forEach((name) => {
      const to = linkOf(OBJS[id], name);
      if (to === null || !at[to]) return;
      const before = prevObjs && prevObjs[id] ? linkOf({ fields: prevObjs[id].fields }, name) : undefined;
      const a = at[id];
      const b = at[to];
      edges.push({ d: `M${a.x + a.w / 2},${a.y + a.h / 2} L${b.x + b.w / 2},${b.y + b.h / 2}`, cls: "edge" + (prevObjs && String(before) !== String(to) ? " chg" : "") });
    });
  }
  return graphBox(nodes, edges, "A tree. The sentence below the code says what changed.");
}

// A list that is used as a binary heap, drawn as the tree it stands for: the children of cell i are 2i+1 and 2i+2.
function heapTree(name, cells, marks, before, T) {
  const n = cells.length;
  const kids = (i) => [2 * i + 1 < n ? 2 * i + 1 : null, 2 * i + 2 < n ? 2 * i + 2 : null];
  const place = binaryLayout([0], kids);
  const nodes = [];
  const edges = [];
  for (let i = 0; i < n; i++) {
    const text = clip(valueText(cells[i]), 5);
    const here = marks.filter((m) => m.at === i).map((m) => ({ name: m.name }));
    const cls = "gnode tree" + (before && before[i] !== JSON.stringify(cells[i]) ? " chg" : "") + (here.length ? " here" : "");
    const w = Math.max(30, 14 + 8 * text.length);
    const target = { cell: [name, i] };
    const node = T.pick ? pickable(el("button", cls), target, T.pick, `${name}[${i}], value ${text}`) : el("div", cls);
    node.textContent = text;
    if (T.pick) addBadge(node, target, T.pick);
    nodes.push({ key: i, x: place[i].col * G.ux + 4 + (G.ux - w) / 2, y: place[i].depth * G.uy + 4, w, h: G.h, node, marks: here });
  }
  for (let i = 1; i < n; i++) {
    const a = nodes[(i - 1) >> 1];
    const b = nodes[i];
    edges.push({ d: `M${a.x + a.w / 2},${a.y + a.h / 2} L${b.x + b.w / 2},${b.y + b.h / 2}`, cls: "edge" });
  }
  return graphBox(nodes, edges, `The list ${name} drawn as a tree: the children of cell i are cells 2i+1 and 2i+2.`);
}

// A tree in which a node may have any number of children: every leaf gets a column of its own, a parent stands
// over the middle of its children. `kidsOf(id)` gives the ids of the children; returns {id: {x, depth}}.
function tidyLayout(roots, kidsOf, all) {
  const place = {};
  let leaf = 0;
  const walk = (id, depth, seen) => {
    seen.add(id);
    const mine = kidsOf(id).filter((k) => !seen.has(k) && !place[k]);
    mine.forEach((k) => walk(k, depth + 1, seen));
    const placed = mine.filter((k) => place[k]);
    place[id] = { x: placed.length ? (place[placed[0]].x + place[placed[placed.length - 1]].x) / 2 : leaf++, depth };
  };
  roots.forEach((r) => {
    if (place[r]) return;
    walk(r, 0, new Set());
    leaf += 0.3; // a gap between two separate trees
  });
  all.forEach((id) => place[id] || walk(id, 0, new Set())); // what no root reaches (a cycle): a tree of its own
  return place;
}

// Nodes that keep their children in a field `children` (a trie, a tree with many children): the key of a child
// is written on the edge that leads to it, and a node that carries something (an `end` flag, a count) is ringed.
function kidsBox(ids, marks, prevObjs, T) {
  const inSet = new Set(ids.map(String));
  const kidsOf = (id) => kidLinks(OBJS[id]).filter((k) => inSet.has(k.id));
  const children = new Set(ids.flatMap((id) => kidsOf(id).map((k) => k.id)));
  const roots = ids.filter((id) => !children.has(String(id)));
  const place = tidyLayout(roots, (id) => kidsOf(id).map((k) => k.id), ids);
  const flagText = (o) => (o.flags || []).map((f) => (f.includes("=") ? f.split("=")[1] : "✓")).join(" ");
  // a node shows its label (a prefix, say) without the quotes of a string, or else what it carries
  const textOf = (o) => clip((o.v || "").replace(/^(['"])(.*)\1$/, "$2") || flagText(o), 6);
  const slot = Math.max(46, ...ids.map((id) => 22 + 8 * textOf(OBJS[id]).length));
  const verts = [];
  const tags = [];
  const edges = [];
  const at = {};
  for (const id of ids) {
    const o = OBJS[id];
    const before = prevObjs && prevObjs[id];
    const text = textOf(o);
    const changed = before && (before.v !== o.v || JSON.stringify(before.flags || []) !== JSON.stringify(o.flags || []));
    const mine = marks[id] || [];
    const cls =
      "gnode tree" + (before ? (changed ? " chg" : "") : prevObjs ? " fresh" : "") + ((o.flags || []).length ? " on" : "") +
      (mine.some((m) => !m.dim && !m.field) ? " here" : mine.some((m) => !m.field) ? " path" : "");
    const w = Math.max(30, 14 + 8 * text.length);
    const target = { obj: Number(id) };
    const node = T.pick ? pickable(el("button", cls), target, T.pick, o.r) : el("div", cls);
    node.textContent = text;
    node.title = [o.r, ...(o.flags || [])].join(" · ");
    if (T.pick) addBadge(node, target, T.pick);
    at[id] = { key: id, x: place[id].x * slot + 6 + (slot - 6 - w) / 2, y: place[id].depth * G.uy + 4, w, h: G.h, node, marks: mine };
    verts.push(at[id]);
  }
  for (const id of ids) {
    const had = prevObjs && prevObjs[id] ? new Set(((fieldOf(prevObjs[id], "children") || {}).items || []).map((x) => String((Array.isArray(x) ? x[1] : x).id))) : null;
    for (const kid of kidsOf(id)) {
      const a = at[id];
      const b = at[kid.id];
      if (!a || !b) continue;
      const [ax, ay, bx, by] = [a.x + a.w / 2, a.y + a.h / 2, b.x + b.w / 2, b.y + b.h / 2];
      edges.push({ d: `M${svgEsc(ax)},${ay} L${svgEsc(bx)},${by}`, cls: "edge" + (had && !had.has(kid.id) ? " chg" : "") });
      if (!kid.label) continue;
      const tw = 8 + 7 * kid.label.length;
      const tag = el("div", "gweight key");
      tag.textContent = kid.label;
      tags.push({ key: `t${kid.id}`, x: (ax + bx) / 2 - tw / 2, y: (ay + by) / 2 - 2, w: tw, h: 14, node: tag, marks: [] });
    }
  }
  return graphBox([...verts, ...tags], edges, "A tree of nodes with their children. The sentence below the code says what changed.");
}

// A list of parents drawn as the trees it stands for: cell i holds the parent of i, and a root holds itself.
function forestTree(name, cells, marks, before, frame, T) {
  const n = cells.length;
  const parent = cells.map((c, i) => (c.t === "int" && Number(c.r) >= 0 && Number(c.r) < n ? Number(c.r) : i));
  const kids = cells.map(() => []);
  parent.forEach((p, i) => p !== i && kids[p].push(i));
  const all = cells.map((_, i) => i);
  const place = tidyLayout(all.filter((i) => parent[i] === i), (i) => kids[i], all);
  const sizes = frame.get(((T.values && T.values[name]) || [])[0]);
  const nodes = [];
  const edges = [];
  for (let i = 0; i < n; i++) {
    const here = marks.filter((m) => m.at === i).map((m) => ({ name: m.name }));
    const changed = before && before[i] !== JSON.stringify(cells[i]);
    const cls = "gnode tree" + (changed ? " chg" : "") + (here.length ? " here" : "");
    const target = { cell: [name, i] };
    const node = T.pick ? pickable(el("button", cls), target, T.pick, `${name}[${i}]: the parent of ${i} is ${parent[i]}`) : el("div", cls);
    node.textContent = String(i);
    if (sizes && sizes.items && sizes.items[i]) node.append(el("span", "gbadge", esc(cellText(sizes.items[i]))));
    if (T.pick) addBadge(node, target, T.pick);
    nodes.push({ key: i, x: place[i].x * 42 + 8, y: place[i].depth * G.uy + 10, w: 30, h: G.h, node, marks: here, changed });
  }
  for (let i = 0; i < n; i++) {
    if (parent[i] === i || place[parent[i]].depth >= place[i].depth) continue;
    const a = nodes[i];
    const b = nodes[parent[i]];
    edges.push({ d: `M${svgEsc(a.x + a.w / 2)},${a.y} L${svgEsc(b.x + b.w / 2)},${b.y + b.h + 2}`, cls: "edge" + (a.changed ? " chg" : ""), head: true });
  }
  return graphBox(nodes, edges, `The list ${name} drawn as trees: every node points to its parent, and a root is its own parent.`);
}

// ----------------------------------------------------------------------------- grids, tables, graphs, intervals
// Drawings that an option of the block asks for: grid=g, table=dp, graph=adj, forest=parent, intervals=xs.

const keyOf = (e) => (!e ? null : e.t === "int" ? Number(e.r) : e.t === "str" ? e.s : null);
const keyId = (k) => (typeof k === "string" ? "s:" : "n:") + k;
const collItems = (e) => (!e || !e.items ? [] : e.t === "dict" ? e.items.map(([k]) => k) : e.items);
const IO_LEGEND = [
  { cls: "rd", text: "read next" },
  { cls: "wr", text: "written next" },
  { cls: "src", text: "the new value came from here" },
];

// A variable of the function `index` of a step, or of the nearest function below it that has one of that name.
function varOf(step, index, name) {
  for (let k = Math.min(index, step.frames.length - 1); k >= 0; k--) {
    const pair = step.frames[k].vars.find(([n]) => n === name);
    if (pair) return pair[1];
  }
  return null;
}

function legend(items) {
  const box = el("div", "dlegend");
  items.forEach((it) => box.append(el("span", "dl-item", `<i class="sw ${it.cls}"></i>${esc(it.text)}`)));
  return box;
}

// The rows of a value that can be drawn as a grid: a list of lists (or tuples), or a list of strings.
function gridRows(e) {
  if (!e || !SEQ_KINDS.has(e.t) || !e.items || !e.items.length) return null;
  const rows = [];
  for (const row of e.items) {
    if (row.t === "str") rows.push([...row.s].map((ch) => ({ t: "str", r: ch, s: ch })));
    else if ((row.t === "list" || row.t === "tuple") && row.items) rows.push(row.items);
    else return null;
  }
  return rows;
}

function cellText(e) {
  if (e.t === "str") return e.s === " " ? "␣" : clip(e.s === undefined ? e.r : e.s, 4);
  if (e.t === "bool") return e.r === "True" ? "T" : "F";
  if (e.t === "float" && e.r.endsWith("inf")) return e.r.replace("inf", "∞");
  if (e.t === "NoneType") return "–";
  return clip(valueText(e), 5);
}

// The letters (or items) that label the rows or columns of a table: one per cell, or one fewer when the table
// has a first row or column for "nothing yet".
function labelsFor(e, n) {
  if (!e) return null;
  const word = (x) => (x.t === "str" && x.s !== " " ? clip(x.s === undefined ? x.r : x.s, 6) : cellText(x));
  const items = e.t === "str" ? [...e.s] : e.items ? e.items.map(word) : null;
  if (!items) return null;
  return items.length === n - 1 ? ["", ...items] : items.length === n ? items : null;
}

// Which cells of the table `name` the next line reads and writes, and where the last new value came from.
function cellIo(name, T) {
  const pick = (list) => new Set((list || []).filter((c) => c[0] === name).map((c) => c.slice(1).join(",")));
  return { rd: pick(T.io && T.io.reads), wr: pick(T.io && T.io.writes), src: pick(T.src) };
}

// "row,column" for every pair of whole numbers that a list, set, deque or the keys of a dict hold.
function cellsIn(e) {
  const out = new Set();
  for (const x of collItems(e)) if (x.items && x.items.length >= 2 && x.items[0].t === "int" && x.items[1].t === "int") out.add(`${x.items[0].r},${x.items[1].r}`);
  return out;
}

// `A` says more about the grid of an array: which block of the array it is, its old rows, and the cells to shade.
function gridBox(name, rows, prev, frame, T, A = null) {
  const box = el("div", "gridbox wide");
  const ncols = Math.max(...rows.map((r) => r.length));
  const before = A ? A.old : gridRows(prev);
  const front = A && A.at.length ? `${A.at.join(",")},` : "";
  const labels = (T.labels && T.labels[name]) || [];
  const rowLab = labels.length ? labelsFor(frame.get(labels[0]), rows.length) : null;
  const colLab = labels.length > 1 ? labelsFor(frame.get(labels[1]), ncols) : null;
  const key = [];
  const at = new Map(); // "row,column" -> the classes of the positions that stand there
  (front ? [] : (T.cells && T.cells[name]) || []).forEach(([rn, cn], n) => {
    if (!(rn in frame.ints) || !(cn in frame.ints)) return;
    const where = `${frame.ints[rn]},${frame.ints[cn]}`;
    const cls = n === 0 ? "at0" : "at1";
    at.set(where, `${at.get(where) || ""} ${cls}`);
    const have = key.find((k) => k.cls === cls);
    if (have) have.text += ` · ${rn}, ${cn}`;
    else key.push({ cls, text: `${rn}, ${cn}` });
  });
  const masks = A ? A.shades : [];
  if (!front) masks.forEach((s, k) => key.push({ cls: `in${k}`, text: s.text }));
  const shades = masks.length ? masks.map((s) => s.cells) : ((T.shade && T.shade[name]) || []).slice(0, 2).map((n, k) => {
    key.push({ cls: `in${k}`, text: `in ${n}` });
    return cellsIn(frame.get(n));
  });
  const isTable = (T.table || []).includes(name) && !T.pick;
  const io = isTable ? cellIo(name, T) : null;
  const table = el("table", "grid");
  const head = el("tr");
  head.append(el("th", "corner"));
  for (let c = 0; c < ncols; c++) head.append(el("th", "", `${colLab ? `<b>${esc(colLab[c]) || "&nbsp;"}</b>` : ""}<span>${c}</span>`));
  table.append(head);
  rows.forEach((row, r) => {
    const tr = el("tr");
    tr.append(el("th", "", `${rowLab ? `<b>${esc(rowLab[r])}</b>` : ""}<span>${r}</span>`));
    row.forEach((cell, c) => {
      const where = `${r},${c}`;
      let cls = "gcell" + (at.get(where) || "");
      if (before && before[r] && before[r][c] !== undefined && JSON.stringify(before[r][c]) !== JSON.stringify(cell)) cls += " chg";
      shades.forEach((set, k) => set.has(front + where) && (cls += ` in${k}`));
      if (io) for (const k of ["rd", "wr", "src"]) if (io[k].has(front + where)) cls += ` ${k}`;
      const text = A ? numText(cell) : cellText(cell);
      const target = T.pick && !front ? { cell: [name, r, c] } : null;
      const node = target ? pickable(el("button", cls), target, T.pick, `${name}${A ? `[${r}, ${c}]` : `[${r}][${c}]`}, value ${text}`) : el("div", cls);
      node.textContent = text;
      if (target) addBadge(node, target, T.pick);
      const td = el("td");
      td.append(node);
      tr.append(td);
    });
    table.append(tr);
  });
  box.append(table);
  if (isTable && !T.ioKey) {
    T.ioKey = true;
    key.push(...IO_LEGEND);
  }
  if (key.length) box.append(legend(key));
  return box;
}

// A graph that is written as a dict from a node to its neighbours, or as a list of lists (the index is the node):
// {keys, edges: [{u, v, w}]}; null when the value is not written that way. A neighbour may come with a weight:
// ("B", 4) in a list, or as the value of a dict of neighbours.
function graphEdges(e) {
  if (!e || !e.items) return null;
  const pairs = e.t === "dict" ? e.items.map(([k, v]) => [keyOf(k), v]) : e.t === "list" ? e.items.map((v, i) => [i, v]) : null;
  if (!pairs) return null;
  const edges = [];
  for (const [u, outs] of pairs) {
    if (u === null || !outs.items) return null;
    for (const x of outs.items) {
      let v;
      let w = null;
      if (outs.t === "dict") [v, w] = [keyOf(x[0]), cellText(x[1])];
      else if (x.items) [v, w] = [keyOf(x.items[0]), x.items[1] ? cellText(x.items[1]) : null];
      else v = keyOf(x);
      if (v === null) return null;
      edges.push({ u, v, w });
    }
  }
  return { keys: pairs.map(([u]) => u), edges };
}

// The nodes that a collection holds: a node itself, or the first part of a pair that is a node, as in (node,
// distance) on a queue or (distance, node) on a heap.
function nodesIn(e, known) {
  const out = new Set();
  for (const x of collItems(e)) {
    const parts = x.items ? x.items : [x];
    const hit = parts.map(keyOf).find((k) => k !== null && known.has(keyId(k)));
    if (hit !== undefined) out.add(keyId(hit));
  }
  return out;
}

function adjBox(name, e, prev, frame, T) {
  const layout = T.graph[name];
  const g = graphEdges(e);
  const was = graphEdges(prev);
  const right = layout.flow === "right";
  const [SX, SY] = right ? [88, 56] : [72, 68];
  const present = new Set([...g.keys, ...g.edges.map((x) => x.v)].map(keyId));
  const marksAt = {};
  const marked = [];
  for (const n of (T.pointers && T.pointers[name]) || []) {
    const k = T.hide.includes(n) ? null : keyOf(frame.get(n));
    if (k === null || !present.has(keyId(k))) continue;
    (marksAt[keyId(k)] = marksAt[keyId(k)] || []).push({ name: n });
    marked.push(keyId(k));
  }
  const key = [];
  const shades = ((T.shade && T.shade[name]) || []).slice(0, 2).map((n, k) => {
    key.push({ cls: `in${k}`, text: `in ${n}` });
    return nodesIn(frame.get(n), present);
  });
  const valName = ((T.values && T.values[name]) || [])[0];
  const vals = valName ? frame.get(valName) : null;
  if (valName) key.push({ cls: "badge", text: `${valName} of the node` });
  const valueAt = (k) => {
    if (!vals || !vals.items) return null;
    if (vals.t !== "dict") return typeof k === "number" ? vals.items[k] || null : null;
    const pair = vals.items.find(([x]) => keyOf(x) === k);
    return pair ? pair[1] : null;
  };
  const at = {};
  const verts = [];
  for (const [k, col, row] of layout.nodes) {
    const id = keyId(k);
    if (!present.has(id)) continue;
    const text = clip(String(k), 5);
    const w = Math.max(30, 14 + 8 * text.length);
    let cls = "gnode vertex" + (marksAt[id] ? " here" : "");
    shades.forEach((set, n) => set.has(id) && (cls += ` in${n}`));
    const target = { cell: [name, k] };
    const node = T.pick ? pickable(el("button", cls), target, T.pick, `node ${k}`) : el("div", cls);
    node.textContent = text;
    const v = valueAt(k);
    if (v) node.append(el("span", "gbadge", esc(cellText(v))));
    if (T.pick) addBadge(node, target, T.pick);
    at[id] = { key: id, cx: col * SX + 30, cy: row * SY + 27, x: col * SX + 30 - w / 2, y: row * SY + 12, w, h: G.h, node, marks: marksAt[id] || [] };
    verts.push(at[id]);
  }
  const have = new Set(g.edges.map((x) => `${keyId(x.u)}>${keyId(x.v)}`));
  const had = was ? new Set(was.edges.map((x) => `${keyId(x.u)}>${keyId(x.v)}`)) : null;
  const done = new Set();
  const lines = [];
  // where the line from the middle of node n towards (x, y) leaves its box
  const border = (n, x, y) => {
    const [dx, dy] = [x - n.cx, y - n.cy];
    const s = Math.min((n.w / 2 + 2) / Math.abs(dx || 1e-9), (n.h / 2 + 2) / Math.abs(dy || 1e-9), 1);
    return [n.cx + dx * s, n.cy + dy * s];
  };
  for (const x of g.edges) {
    const a = at[keyId(x.u)];
    const b = at[keyId(x.v)];
    const id = a && b ? `${a.key}>${b.key}` : "";
    const back = a && b ? `${b.key}>${a.key}` : "";
    if (!a || !b || a === b || done.has(id) || (!layout.directed && done.has(back))) continue;
    done.add(id);
    const len = Math.hypot(b.cx - a.cx, b.cy - a.cy) || 1;
    const [nx, ny] = [-(b.cy - a.cy) / len, (b.cx - a.cx) / len];
    let bend = layout.directed && have.has(back) ? 9 : 0; // two arrows between the same nodes: one arc each
    for (const c of verts) {
      if (c === a || c === b) continue;
      const t = Math.max(0, Math.min(1, ((c.cx - a.cx) * (b.cx - a.cx) + (c.cy - a.cy) * (b.cy - a.cy)) / (len * len)));
      if (Math.hypot(a.cx + t * (b.cx - a.cx) - c.cx, a.cy + t * (b.cy - a.cy) - c.cy) >= Math.max(c.w, c.h) / 2 + 5) continue;
      // around the node that stands in the way: on the side it is not on, and over the top of a node that is
      // right on the line, because the names of the variables are written under the nodes
      const side = (c.cx - a.cx) * nx + (c.cy - a.cy) * ny;
      bend = Math.abs(side) > 1 ? (side > 0 ? -26 : 26) : ny > 0 || (ny === 0 && nx > 0) ? -26 : 26;
    }
    const [mx, my] = [(a.cx + b.cx) / 2 + nx * bend * 2, (a.cy + b.cy) / 2 + ny * bend * 2];
    const [sx, sy] = bend ? border(a, mx, my) : border(a, b.cx, b.cy);
    const [ex, ey] = bend ? border(b, mx, my) : border(b, a.cx, a.cy);
    const fresh = had && !had.has(id) && (layout.directed || !had.has(back));
    const active = marked.length > 1 && ((marked[0] === a.key && marked[1] === b.key) || (!layout.directed && marked[0] === b.key && marked[1] === a.key));
    // the weight a little before the middle: where two edges cross, their weights do not land on each other
    const [px, py] = bend ? [(sx + 2 * mx + ex) / 4, (sy + 2 * my + ey) / 4] : [sx + (ex - sx) * 0.4, sy + (ey - sy) * 0.4];
    lines.push({ id, bend, sx, sy, mx, my, ex, ey, px, py, w: x.w, cls: "edge" + (fresh || active ? " chg" : "") });
  }
  // an arc may rise above the top row or reach past the last node: make room for it
  const top = Math.min(0, ...lines.filter((l) => l.bend).map((l) => (l.sy + 2 * l.my + l.ey) / 4 - 10));
  const left = Math.min(0, ...lines.filter((l) => l.bend).map((l) => (l.sx + 2 * l.mx + l.ex) / 4 - 10));
  verts.forEach((n) => {
    n.x -= left;
    n.y -= top;
  });
  const edges = [];
  const tags = [];
  let [farX, farY] = [0, 0];
  for (const l of lines) {
    const P = (x, y) => `${svgEsc(x - left)},${svgEsc(y - top)}`;
    edges.push({ d: l.bend ? `M${P(l.sx, l.sy)} Q${P(l.mx, l.my)} ${P(l.ex, l.ey)}` : `M${P(l.sx, l.sy)} L${P(l.ex, l.ey)}`, cls: l.cls, head: layout.directed });
    [farX, farY] = [Math.max(farX, (l.sx + 2 * l.mx + l.ex) / 4 - left), Math.max(farY, (l.sy + 2 * l.my + l.ey) / 4 - top)];
    if (l.w === null) continue;
    const tw = 8 + 6.6 * l.w.length;
    const tag = el("div", "gweight");
    tag.textContent = l.w;
    tags.push({ key: `w${l.id}`, x: l.px - left - tw / 2, y: l.py - top - 7, w: tw, h: 14, node: tag, marks: [] });
  }
  const drawing = graphBox([...verts, ...tags], edges, `The graph ${name}: nodes and the edges between them.`);
  drawing.style.width = `${Math.max(parseFloat(drawing.style.width), farX + 14)}px`;
  drawing.style.height = `${Math.max(parseFloat(drawing.style.height), farY + 14)}px`;
  const box = el("div", "adjbox wide");
  box.append(drawing);
  if (key.length) box.append(legend(key));
  return box;
}

const isIntervals = (e) =>
  Boolean(e) && SEQ_KINDS.has(e.t) && Boolean(e.items) &&
  e.items.every((x) => (x.t === "list" || x.t === "tuple") && x.items && x.items.length === 2 && x.items.every((y) => y.t === "int" || y.t === "float"));

// A list of [start, end] pairs as bars over one scale, one row per pair; every list that intervals= names in the
// same function shares the scale, so that a result lines up with its input.
function intervalsBox(name, e, prev, frame, T) {
  const box = el("div", "ivbox wide");
  if (!e.items.length) {
    box.append(el("div", "seq-empty", "empty"));
    return box;
  }
  const ends = (T.intervals || []).map((n) => (n === name ? e : frame.get(n))).filter(isIntervals).flatMap((v) => v.items.flatMap((x) => x.items.map((y) => Number(y.r))));
  const [lo, hi] = [Math.min(...ends), Math.max(...ends)];
  const W = 164; // the ends as numbers and the names of positions must fit beside the bars
  const unit = W / Math.max(1, hi - lo);
  const names = ((T.pointers && T.pointers[name]) || []).filter((n) => n in frame.ints && !T.hide.includes(n));
  const before = prev && prev.items ? prev.items.map((x) => JSON.stringify(x)) : null;
  e.items.forEach((x, i) => {
    const [s, t] = x.items.map((y) => Number(y.r));
    const here = names.filter((n) => frame.ints[n] === i || frame.ints[n] === i - e.items.length);
    const row = el("div", "iv-row");
    row.append(el("span", "iv-idx", String(i)));
    const track = el("div", "iv-track");
    track.style.width = `${W + 4}px`;
    const cls = "iv-bar" + (before && before[i] !== JSON.stringify(x) ? " chg" : "") + (here.length ? " here" : "");
    const target = { cell: [name, i] };
    const bar = T.pick ? pickable(el("button", cls), target, T.pick, `${name}[${i}], from ${s} to ${t}`) : el("div", cls);
    bar.style.left = `${svgEsc((s - lo) * unit)}px`;
    bar.style.width = `${svgEsc(Math.max(4, (t - s) * unit))}px`;
    if (T.pick) addBadge(bar, target, T.pick);
    track.append(bar);
    row.append(track, el("span", "iv-text", `${esc(x.items[0].r)}–${esc(x.items[1].r)}`));
    if (here.length) row.append(el("span", "iv-mark", `← ${here.map(esc).join(", ")}`));
    box.append(row);
  });
  const axis = el("div", "iv-axis");
  axis.style.width = `${W + 4}px`;
  const stepSize = Math.max(1, Math.ceil((hi - lo) / 10));
  for (let v = Math.ceil(lo); v <= hi; v += stepSize) {
    const tick = el("span", "iv-tick", String(v));
    tick.style.left = `${svgEsc((v - lo) * unit)}px`;
    axis.append(tick);
  }
  box.append(axis);
  return box;
}

// The objects of a step: the linked nodes, the trees, then a card for every other object.
function objectsPanel(step, prevStep, T) {
  const ids = Object.keys(OBJS);
  if (!ids.length) return null;
  const prevObjs = prevStep ? prevStep.objs || {} : null;
  const marks = refMarks(step);
  const panel = el("section", "tobjs");
  const chain = ids.filter((id) => isChainNode(OBJS[id]));
  const tree = ids.filter((id) => isTreeNode(OBJS[id]));
  const kids = ids.filter((id) => isKidsNode(OBJS[id]));
  const other = ids.filter((id) => !chain.includes(id) && !tree.includes(id) && !kids.includes(id));
  if (chain.length) panel.append(chainBox(chain, marks, prevObjs, T));
  if (tree.length) panel.append(treeBox(tree, marks, prevObjs, T));
  if (kids.length) panel.append(kidsBox(kids, marks, prevObjs, T));
  for (const id of other) {
    const o = OBJS[id];
    const card = el("div", "objcard");
    const names = (marks[id] || []).map((m) => m.name).join(", ");
    card.append(el("div", "objcard-title", `${esc(o.cls)}${names ? ` <span class="muted">· ${esc(names)}</span>` : ""}`));
    const before = prevObjs && prevObjs[id] ? Object.fromEntries(prevObjs[id].fields) : null;
    for (const [name, e] of o.fields) {
      const row = el("div", "var");
      row.append(el("div", "var-name", `<b>${esc(name)}</b>${e.t === "array" ? kindNote(e) : ""}`));
      const val = el("div", "var-val");
      const ints = Object.fromEntries(o.fields.filter(([, x]) => x.t === "int").map(([k, x]) => [k, Number(x.r)]));
      val.append(valueNode(name, e, before ? before[name] || null : null, { ints, get: (n) => fieldOf(o, n) || null }, T));
      row.append(val);
      card.append(row);
    }
    panel.append(card);
  }
  return panel;
}

// The calls of a recursive function so far, as a tree: the call that is running, the calls that wait for it,
// and what the finished ones returned.
function callsPanel(calls, i, step) {
  const seen = calls.filter((c) => c.from <= i);
  if (!seen.length) return null;
  const stack = step.frames.map((f) => f.fid);
  const running = stack[stack.length - 1];
  const text = (c) => `${c.name}(${c.args})`;
  // a slot is wide enough for the widest call and for the widest "returned ..." label under one
  const widest = Math.max(...seen.map((c) => Math.max(text(c).length, c.to !== null && c.to <= i ? `returned ${c.ret}`.length + 1 : 0)));
  const slot = widest * 7 + 20;
  const kids = {};
  seen.forEach((c) => (kids[c.parent] = kids[c.parent] || []).push(c));
  const place = {};
  let leaf = 0;
  const walk = (c, depth) => {
    const mine = kids[c.id] || [];
    mine.forEach((k) => walk(k, depth + 1));
    const x = mine.length ? (place[mine[0].id].x + place[mine[mine.length - 1].id].x) / 2 : leaf++;
    place[c.id] = { x, depth };
  };
  seen.filter((c) => c.parent === null || !place[c.parent]).forEach((c) => place[c.id] || walk(c, 0));
  const nodes = [];
  const edges = [];
  const at = {};
  for (const c of seen) {
    const done = c.to !== null && c.to <= i;
    const cls = "gnode call" + (c.id === running && !done ? " here" : stack.includes(c.id) && !done ? " path" : done ? " done" : "") + (c.to === i ? " chg" : "");
    const node = el("div", cls);
    node.textContent = text(c);
    const n = { key: c.id, x: place[c.id].x * slot + 4, y: place[c.id].depth * G.uy + 4, w: slot - 10, h: 24, node, marks: done ? [{ name: `returned ${c.ret}`, dim: c.to !== i }] : [] };
    at[c.id] = n;
    nodes.push(n);
  }
  for (const c of seen) {
    if (c.parent === null || !at[c.parent]) continue;
    const a = at[c.parent];
    const b = at[c.id];
    edges.push({ d: `M${a.x + a.w / 2},${a.y + a.h / 2} L${b.x + b.w / 2},${b.y + b.h / 2}`, cls: "edge" });
  }
  const panel = el("section", "tobjs calls");
  panel.append(el("div", "tframe-title", "The calls so far"));
  const box = graphBox(nodes, edges, "The calls so far, as a tree: each call under the call that made it.");
  box.querySelectorAll(".gmark .arrow").forEach((a) => a.remove());
  panel.append(box);
  return panel;
}

// Do the arrays of a run make a tall column at some step? Then they are laid out side by side under the code.
function tallArrays(T, limit = 380) {
  const height = (e) => {
    if (e.t !== "array") return 0;
    const n = e.shape.length;
    const blocks = e.shape.slice(0, -2).reduce((a, x) => a * x, 1);
    const own = !e.items || !n ? 30 : n === 1 ? 64 : blocks * (e.shape[n - 2] * 29 + 34) + 14;
    return own + (e.g ? height(e.g) : 0);
  };
  const total = (pairs) => pairs.reduce((sum, [name, e]) => sum + (T.hide.includes(name) ? 0 : height(e)), 0);
  return T.steps.some((s) => total([...s.frames.flatMap((f) => f.vars), ...Object.values(s.objs || {}).flatMap((o) => o.fields)]) > limit);
}

function traceNode(b, ctx) {
  const node = shell(b, BLOCK_LABEL.trace, b.asks ? "It stops where it wants a prediction from you. Nothing here is graded." : "Watch the variables change. Nothing here is graded.");
  if (b.prompt) node.append(mdBox(b.prompt));
  const lines = b.code.split("\n");
  const stage = el("div", "trace");
  stage.tabIndex = 0;
  stage.setAttribute("role", "group");
  stage.setAttribute("aria-label", "Step-through view. Left and right arrow keys move one step.");
  const codePane = el("div", "tr-code");
  const colour = typeof codeHtml === "function" && window.CodeMirror;
  const lineNodes = lines.map((text, i) => {
    const row = el("div", "tr-line", `<span class="tr-gutter"></span><span class="tr-no">${i + 1}</span><code class="hl"></code>`);
    const code = row.querySelector("code");
    if (colour) code.innerHTML = codeHtml(text);
    else code.textContent = text;
    codePane.append(row);
    return row;
  });
  const statePane = el("div", "tr-state", `<p class="muted small">The variables appear here once you start.</p>`);
  stage.append(codePane, statePane);
  const note = el("p", "tr-note");
  note.setAttribute("aria-live", "polite");
  const controls = el(
    "div",
    "tr-controls",
    `<button class="primary" data-go="start">Start stepping</button>
     <button data-go="first" aria-label="Back to the first step" title="First step" hidden>⏮</button>
     <button data-go="back" aria-label="One step back" hidden>← Back</button>
     <button class="primary" data-go="next" aria-label="One step forward" hidden>Next →</button>
     <button data-go="last" aria-label="Forward to the next question or the end" title="To the next stop" hidden>⏭</button>
     <input type="range" min="0" max="0" value="0" aria-label="Step" hidden>
     <span class="muted small tr-count"></span>`,
  );
  const askBox = el("div", "tr-ask");
  askBox.hidden = true;
  const after = el("div", "feedback");
  node.append(stage, note, controls, askBox, after);
  if (b.native) node.append(nativeBox(b));
  const [startBtn, firstBtn, backBtn, nextBtn, lastBtn] = controls.querySelectorAll("button");
  const slider = controls.querySelector("input");
  const count = controls.querySelector(".tr-count");

  let T = null; // the recorded run
  let i = 0; // the step shown
  let reached = 0; // the furthest step shown so far
  const answered = new Map(); // step index -> was the prediction right?
  let lastVerdict = "";
  const gate = (k) => Boolean(T.steps[k].ask) && !answered.has(k);

  function render() {
    const step = T.steps[i];
    const prev = i > 0 ? T.steps[i - 1] : null;
    lineNodes.forEach((row, n) => {
      const next = step.event !== "end" && n + 1 === step.line;
      const ran = prev && n + 1 === prev.line && !next;
      row.className = "tr-line" + (next ? " next" : "") + (ran ? " ran" : "");
      row.querySelector(".tr-gutter").textContent = next ? (step.event === "return" ? "↩" : "▶") : ran ? (step.raised ? "✗" : "✓") : "";
      row.classList.toggle("failed", Boolean(ran && step.raised));
    });
    statePane.innerHTML = "";
    OBJS = step.objs || {};
    T.io = step.io || null;
    T.ioKey = false;
    T.src = prev && prev.io && prev.io.writes.length ? prev.io.reads : null;
    const drawing = objectsPanel(step, prev, T);
    if (drawing) statePane.append(drawing);
    const calls = T.calls ? callsPanel(T.calls, i, step) : null;
    if (calls) statePane.append(calls);
    fitDrawing(drawing);
    fitDrawing(calls);
    const owners = {};
    T.memory = {};
    // The running function is drawn first, next to the code; its callers follow. Owners of shared objects are
    // decided in call order, so that a callee's list is described as "the same list as ... in the caller".
    const frames = [];
    const last = step.frames.length - 1;
    step.frames.forEach((f, index) => {
      // a frame without variables only earns its place while it is the one running
      const empty = !f.ret && f.vars.every(([name]) => T.hide.includes(name));
      // an earlier call of the function that runs now (recursion) is one line
      const earlier = index < last && f.name !== "<module>" && f.name === step.frames[last].name;
      const node = earlier ? compactFrame(f, step, index) : frameNode(f, index, step, prev, T, owners);
      if (!empty || index === last) frames.unshift(node);
    });
    statePane.append(...frames);
    statePane.querySelectorAll(".heap-both, .wide").forEach((box) => fitDrawing(box, 0.72));
    const printed = T.output.slice(0, step.out);
    if (printed) {
      statePane.append(el("div", "tr-out-label muted small", "Printed so far"));
      const out = el("pre", "run-out");
      out.textContent = printed;
      statePane.append(out);
    }
    const ahead = i > 0 && step.event === "line" ? ` Next: line ${step.line}.` : "";
    note.innerHTML = `${lastVerdict}${inlineMd(step.note)}${esc(ahead)}`;
    lastVerdict = "";
    const stop = gate(i);
    const atEnd = i === T.steps.length - 1;
    firstBtn.disabled = backBtn.disabled = i === 0;
    nextBtn.disabled = lastBtn.disabled = atEnd || stop;
    slider.max = String(reached);
    slider.value = String(i);
    slider.disabled = reached === 0;
    count.textContent = `step ${i + 1} of ${T.steps.length}`;
    askBox.hidden = !stop;
    if (stop) showAsk(step);
    if (atEnd && !after.dataset.done) {
      after.dataset.done = "1";
      const right = [...answered.values()].filter(Boolean).length;
      const score = answered.size ? `You predicted ${right} of ${answered.size} stops correctly. ` : "";
      after.append(el("div", "verdict ok", `✓ ${score}That was the whole run.`));
      if (b.explain) after.append(mdBox(b.explain, "md explainbox"));
      node.classList.add("resolved");
    }
  }

  function showAsk(step) {
    askBox.innerHTML = `<label><b>Predict first.</b> Line ${step.line} runs next. What will <code>${esc(step.ask.expr)}</code> be once it has run?
      <input type="text" class="tr-answer" autocomplete="off" spellcheck="false" aria-label="Your prediction"></label>
      <button class="primary">Check</button><button class="link">Show me</button>`;
    const input = askBox.querySelector("input");
    const [checkBtn, showBtn] = askBox.querySelectorAll("button");
    const send = async (payload) => {
      if (!payload.reveal && !input.value.trim()) return input.focus(); // an empty box is not a prediction
      checkBtn.disabled = showBtn.disabled = true;
      try {
        const r = await api("POST", "/api/learn/trace/check", { lesson: ctx.lessonId, key: b.key, step: i, ...payload });
        answered.set(i, r.correct);
        const value = `<code>${esc(r.expr)}</code> becomes <code>${esc(r.text)}</code>`;
        lastVerdict = payload.reveal
          ? `<span class="tr-verdict">${value}.</span> `
          : `<span class="tr-verdict ${r.correct ? "ok" : "no"}">${r.correct ? "✓ Right" : "✗ Not this time"}: ${value}.</span> `;
        i += 1;
        reached = Math.max(reached, i);
        render();
        stage.focus({ preventScroll: true });
      } catch (e) {
        toast(e.message, "error");
        checkBtn.disabled = showBtn.disabled = false;
      }
    };
    checkBtn.onclick = () => send({ answer: input.value });
    showBtn.onclick = () => send({ reveal: true });
    input.addEventListener("keydown", (e) => {
      e.stopPropagation(); // arrow keys move the cursor here, not the trace
      if (e.key === "Enter") {
        e.preventDefault();
        send({ answer: input.value });
      }
    });
    input.focus({ preventScroll: true });
  }

  function go(where) {
    if (!T) return;
    if (where === "first") i = 0;
    else if (where === "back") i = Math.max(0, i - 1);
    else if (where === "next") {
      if (gate(i) || i >= T.steps.length - 1) return;
      i += 1;
    } else if (where === "last") {
      while (i < T.steps.length - 1 && !gate(i)) i += 1;
    } else i = Math.max(0, Math.min(reached, where));
    reached = Math.max(reached, i);
    render();
  }

  startBtn.onclick = async () => {
    startBtn.disabled = true;
    startBtn.textContent = "Loading…";
    try {
      T = await api("POST", "/api/learn/trace", { lesson: ctx.lessonId, key: b.key });
      startBtn.hidden = true;
      stage.classList.toggle("flow", tallArrays(T));
      [firstBtn, backBtn, nextBtn, lastBtn, slider].forEach((x) => (x.hidden = false));
      render();
      stage.focus({ preventScroll: true });
    } catch (e) {
      toast(e.message, "error");
      startBtn.disabled = false;
      startBtn.textContent = "Start stepping";
    }
  };
  firstBtn.onclick = () => go("first");
  backBtn.onclick = () => go("back");
  nextBtn.onclick = () => go("next");
  lastBtn.onclick = () => go("last");
  slider.oninput = () => go(Number(slider.value));
  node.addEventListener("keydown", (e) => {
    // anywhere in the block (after a click on Next the button has the focus), but not while typing or on the slider
    if (!T || ["INPUT", "TEXTAREA"].includes(e.target.tagName) || e.metaKey || e.ctrlKey || e.altKey) return;
    const where = { ArrowRight: "next", ArrowLeft: "back", Home: "first", End: "last" }[e.key];
    if (!where) return;
    e.preventDefault();
    e.stopPropagation();
    go(where);
  });
  return node;
}

// ----------------------------------------------------------------------------- by-hand exercises
// The learner makes the moves of a program they never see. The server holds the program and its recorded run
// (gymlib/learning.py: hand_start, hand_move) and sends one drawing at a time; a move is one or two clicks.

const HAND_HOW = {
  pick: "Click the one that comes next.",
  swap: "Click the two that swap places.",
  link: "Click the node whose arrow changes, then the node it must point to (or None).",
};

function handNode(b, ctx) {
  const node = shell(b, BLOCK_LABEL.hand, "You make the moves. Every move is checked.");
  node.append(mdBox(b.prompt));
  const stage = el("div", "hand-stage");
  const info = el("p", "tr-note");
  info.setAttribute("aria-live", "polite");
  const controls = el(
    "div",
    "tr-controls",
    `<button class="primary" data-go="start">Start</button>
     <button data-go="none" hidden>None</button>
     <button class="primary" data-go="done" hidden>Done: nothing is left to do</button>
     <button class="link" data-go="show" hidden>Show me the move</button>
     <button class="link" data-go="again" hidden>Start again</button>`,
  );
  const after = el("div", "feedback");
  node.append(stage, info, controls, after);
  const [startBtn, noneBtn, doneBtn, showBtn, againBtn] = controls.querySelectorAll("button");
  let V = null; // the drawing that waits for a move
  let before = null; // the drawing before the last move, to show what changed
  let selected = []; // what has been clicked for the move so far
  let made = []; // the moves made so far (pick: numbered in the drawing)
  let busy = false;

  // the list a clicked cell belongs to, what stands in the cell, and whether the items of the list have moved along
  const listOf = (view, t) => (t.cell && t.cell.length === 2 ? (view.vars.find(([n]) => n === t.cell[0]) || [])[1] : null);
  const itemsOf = (view, t) => (listOf(view, t) || {}).items || [];
  const itemAt = (view, t, by = 0) => JSON.stringify(itemsOf(view, t)[(t.cell ? t.cell[1] : 0) + by] || null);
  const hasShifted = (old, now, t) =>
    itemsOf(old, t).length !== itemsOf(now, t).length ||
    (itemAt(now, t) !== itemAt(old, t) && (itemAt(now, t) === itemAt(old, t, 1) || itemAt(now, t) === itemAt(old, t, -1)));

  const cellName = ([seq, ...at]) => {
    if (V && V.graph && V.graph[seq]) return String(at[0]);
    if (V && V.vars.some(([n, e]) => n === seq && e.t === "array")) return `${seq}[${at.join(", ")}]`;
    return seq + at.map((x) => `[${x}]`).join("");
  };
  const nameOf = (t, objs) => (t.cell ? cellName(t.cell) : t.none ? "None" : objs[t.obj] ? objs[t.obj].v || objs[t.obj].cls : "a node");
  const moveText = (move, objs) => {
    const names = move.map((t) => `<code>${esc(nameOf(t, objs))}</code>`);
    if (b.verb === "swap") return `${names[0]} and ${names[1]} swap places`;
    if (b.verb === "link") return `the arrow of ${names[0]} now points to ${names[1]}`;
    return names[0];
  };

  function draw() {
    OBJS = V.objs;
    stage.innerHTML = "";
    const badges = new Map();
    // a cell or node that was picked more than once shows every one of its turns
    if (b.verb === "pick") {
      made.forEach((m, n) => {
        if (m.moved && itemAt(V, m.target) !== m.item) return; // the list has shifted: another item stands there now
        badges.set(m.key, badges.has(m.key) ? `${badges.get(m.key)}, ${n + 1}` : String(n + 1));
      });
    }
    const T = { ...V, hide: [], pick: { on: click, selected, badges } };
    const step = { frames: [{ name: "<module>", fid: 0, vars: V.vars }], objs: V.objs };
    const prev = before ? { frames: [{ name: "<module>", fid: 0, vars: before.vars }], objs: before.objs } : null;
    stage.classList.toggle("flow", tallArrays({ hide: [], steps: [{ frames: step.frames }] }, 250)); // tall grids stand side by side
    const drawing = objectsPanel(step, prev, T);
    if (drawing) stage.append(drawing);
    fitDrawing(drawing);
    const ints = { ...(V.ints || {}), ...Object.fromEntries(V.vars.filter(([, e]) => e.t === "int").map(([k, e]) => [k, Number(e.r)])) };
    const old = before ? Object.fromEntries(before.vars) : null;
    const now = { ...(V.extra || {}), ...Object.fromEntries(V.vars) };
    for (const [name, e] of V.vars) {
      if (e.t === "ref") continue; // drawn above, with its name under the node
      const row = el("div", "var");
      row.append(el("div", "var-name", `<b>${esc(name)}</b>`));
      const val = el("div", "var-val");
      val.append(valueNode(name, e, old ? old[name] || null : null, { ints, get: (n) => now[n] || null }, T));
      if (val.querySelector(".seq")) row.classList.add("has-seq");
      row.append(val);
      stage.append(row);
    }
    stage.querySelectorAll(".heap-both, .wide").forEach((box) => fitDrawing(box, 0.72));
    stage.setAttribute("aria-label", V.text.join(". "));
  }

  async function send(payload) {
    if (busy || !V) return;
    busy = true;
    try {
      const r = await api("POST", "/api/learn/hand/move", { lesson: ctx.lessonId, key: b.key, n: V.n, ...payload });
      selected = [];
      if (r.finished) return finish(r);
      if (r.view) {
        if (b.verb === "pick") {
          made.push({ key: targetKey(r.move[0]), target: r.move[0], item: itemAt(V, r.move[0]), moved: false });
          for (const m of made) m.moved = m.moved || hasShifted(V, r.view, m.target);
        }
        const text = moveText(r.move, V.objs);
        info.innerHTML = r.revealed ? `<span class="tr-verdict">The move was: ${text}.</span>` : `<span class="tr-verdict ok">✓ Right: ${text}.</span>`;
        before = V;
        V = r.view;
        showBtn.hidden = true;
      } else {
        info.innerHTML = `<span class="tr-verdict no">✗ ${esc(r.message)}</span>`;
        showBtn.hidden = !(r.tries >= 2);
      }
      draw();
    } catch (e) {
      toast(e.message, "error");
      againBtn.hidden = false; // the server lost the run (it was restarted): offer a fresh start
    } finally {
      busy = false;
    }
  }

  function click(target) {
    const key = targetKey(target);
    if (b.verb === "pick") return send({ targets: [target] });
    if (selected.includes(key)) selected = [];
    else selected.push(key);
    if (selected.length < 2) {
      info.innerHTML = selected.length ? (b.verb === "swap" ? "Now click the one it swaps with." : "Now click where its arrow must point, or None.") : esc(HAND_HOW[b.verb]);
      return draw();
    }
    return send({ targets: selected.map(targetOf) });
  }

  function finish(r) {
    V = null;
    setState(node, r.state);
    [noneBtn, doneBtn, showBtn].forEach((x) => (x.hidden = true));
    againBtn.hidden = false;
    info.textContent = "";
    stage.querySelectorAll(".pickable").forEach((x) => (x.disabled = true));
    const score = r.misses ? `You finished it with ${plural(r.misses, "wrong move")}.` : "Every move was right.";
    after.innerHTML = `<div class="verdict ok">✓ ${score}</div>`;
    if (r.explain) after.append(mdBox(r.explain, "md explainbox"));
    if (ctx.onUpdate) ctx.onUpdate(r, b);
  }

  async function start() {
    startBtn.disabled = againBtn.disabled = true;
    try {
      const r = await api("POST", "/api/learn/hand", { lesson: ctx.lessonId, key: b.key });
      V = r.view;
      before = null;
      selected = [];
      made = [];
      after.innerHTML = "";
      startBtn.hidden = againBtn.hidden = showBtn.hidden = true;
      doneBtn.hidden = false;
      noneBtn.hidden = b.verb !== "link";
      info.textContent = HAND_HOW[b.verb];
      draw();
    } catch (e) {
      toast(e.message, "error");
    } finally {
      startBtn.disabled = againBtn.disabled = false;
    }
  }

  startBtn.onclick = againBtn.onclick = start;
  doneBtn.onclick = () => send({ done: true });
  showBtn.onclick = () => send({ reveal: true });
  noneBtn.onclick = () => (selected.length === 1 ? click({ none: true }) : (info.textContent = "First click the node whose arrow changes."));
  setState(node, b.state);
  if (b.state && b.state.ok) {
    startBtn.textContent = "Do it again";
    after.innerHTML = `<div class="verdict ok">✓ Done${b.state.first_ok ? ", without a wrong move" : ""}.</div>`;
    if (b.explain) after.append(mdBox(b.explain, "md explainbox"));
  }
  return node;
}

// ----------------------------------------------------------------------------- planner: weeks and hours
// The learner says how many hours a week they have and for how many weeks; the server lays the lessons that are
// left over those weeks (learning.plan_view) every time the page is opened, so the plan follows what was done.

const hm = (minutes) => {
  const h = Math.floor(Math.round(minutes) / 60);
  const m = Math.round(minutes) % 60;
  return h ? `${h} h${m ? ` ${String(m).padStart(2, "0")}` : ""}` : `${m} min`;
};

async function showPlan() {
  showView("learn");
  const box = $("#learn");
  box.innerHTML = `<p class="muted">Loading…</p>`;
  document.title = "Your plan — Training Gym";
  L.lesson = null;
  try {
    renderPlan(await api("GET", "/api/learn/plan"));
  } catch (e) {
    box.innerHTML = `<p class="crumbs"><a href="#learn">Learn</a></p><p class="lock">${esc(e.message)}</p>`;
  }
}

function renderPlan(v) {
  const box = $("#learn");
  const left = v.minutes;
  const paces = v.paces.map((p) => `${p.hours} h a week: ${plural(p.core, "week")}`).join(" · ");
  let html = `<p class="crumbs"><a href="#learn">Learn</a> › Your plan</p><h1>Your plan</h1>
    <p class="muted">Say how many hours a week you have and in how many weeks you want to be through. The gym lays the lessons
    that are left over those weeks, in course order, and tells you whether they fit. It works the plan out again every time you
    open it, from what you have actually done.</p>`;
  if (v.set) {
    let cls = "ok";
    let text = `<b>On track.</b> What is left fits the ${plural(v.weeks_left, "week")} you have.`;
    if (v.finished) text = `<b>Everything in the plan is done.</b>`;
    else if (!v.fits) {
      cls = "warn";
      const why = v.over ? "The weeks of the plan are over" : `What is left does not fit the ${plural(v.weeks_left, "week")} you have`;
      const way = v.deep && v.core_fits ? `, or leave the lessons that go deeper for later (untick the box and set the plan again)` : "";
      text = `<b>${why}.</b> At ${v.hours} h a week it takes ${plural(v.weeks_needed, "more week")}. To finish in time you need about <b>${v.needed_hours} h a week</b>${way}.`;
    }
    const done = v.done_this_week.length ? ` Done this week already: ${v.done_this_week.map((x) => esc(x.title)).join(", ")} (${hm(v.spent)}).` : "";
    html += `<section class="card"><h2>Week ${v.week} of ${v.weeks} <span class="muted small">${v.hours} h a week · ${v.deep ? "all lessons" : "core lessons"}${v.parts.every((p) => p.chosen) ? "" : ` of ${v.parts.filter((p) => p.chosen).map((p) => esc(p.title)).join(", ")}`} · set ${fmtDate(v.start)}, ends ${fmtDate(v.end)}</span></h2>
      <div class="banner ${cls}">${text}</div>
      <p class="muted small">Of every week, ${Math.round(v.review_share * 100)}% is kept for the reviews that come back, which leaves ${hm(v.per_week)} for new lessons.${done}</p></section>`;
    for (const w of v.schedule) {
      if (!w.lessons.length) continue;
      const chip = w.now ? ` <span class="chip">this week</span>` : w.late ? ` <span class="chip late">after the plan ends</span>` : "";
      html += `<section class="card module week${w.now ? " now" : ""}"><h2>Week ${w.n} <span class="muted small">from ${fmtDate(w.from)} · ${hm(w.minutes)}</span>${chip}</h2>
        <ul class="lessons">${w.lessons.map((x) => lessonRow({ ...x, minutes: x.planned }, {})).join("")}</ul></section>`;
    }
    if (v.left_out.length)
      html += `<section class="card module"><h2>Left out <span class="muted small">they go deeper · ${hm(left.deep)}</span></h2>
        <p class="muted">Not needed for the gym's core exercises. Tick the box below to plan them too.</p>
        <ul class="lessons">${v.left_out.map((x) => lessonRow({ ...x, minutes: x.planned }, {})).join("")}</ul></section>`;
  }
  const deepBox = v.lessons.deep || (v.set && v.deep) ? `<label class="plan-check"><input type="checkbox" name="deep" ${v.set && v.deep ? "checked" : ""}> include the lessons that go deeper</label>` : "";
  const several = v.parts.length > 1;
  const partBoxes = several
    ? `<fieldset class="plan-parts"><legend>Parts of the course</legend>${v.parts
        .map((p) => `<label class="plan-check"><input type="checkbox" name="part" value="${esc(p.id)}"${p.chosen ? " checked" : ""}> ${esc(p.title)} <span class="muted small">${plural(p.lessons, "lesson")} left, core about ${hm(p.minutes.core)}</span></label>`)
        .join("")}</fieldset>`
    : "";
  html += `<section class="card"><h2>${v.set ? "Change the plan" : "Set a plan"}</h2>
    <p>Left to do: <b>${plural(v.lessons.core, "core lesson")}</b>, about <b>${hm(left.core)}</b>${v.lessons.deep ? `, and ${v.lessons.deep} that go deeper, about ${hm(left.deep)}` : ""}.
    <span class="muted small">At ${paces}.</span></p>
    <form id="plan-form" class="plan-form">
      <label>Hours a week <input type="number" name="hours" min="${v.limits.hours[0]}" max="${v.limits.hours[1]}" step="0.5" value="${v.set ? v.hours : 5}" required></label>
      <label>Weeks <input type="number" name="weeks" min="${v.limits.weeks[0]}" max="${v.limits.weeks[1]}" step="1" value="${v.set ? v.weeks : 8}" required></label>
      ${deepBox}
      ${partBoxes}
      <button class="primary">${v.set ? "Set again, from today" : "Make the plan"}</button>
      ${v.set ? `<button type="button" class="link" id="plan-clear">remove the plan</button>` : ""}
    </form>
    <p class="muted small">The times are the lessons' own estimates${v.factor !== 1 ? `, times ${v.factor} for your level` : ""}; a lesson you have begun counts for what is left of it.
    Lessons that you finished or skipped, and modules that are optional at your level, are not planned. Removing the plan does not touch your progress.</p></section>`;
  box.innerHTML = html;
  const form = $("#plan-form");
  form.onsubmit = async (ev) => {
    ev.preventDefault();
    const data = new FormData(form);
    try {
      renderPlan(await api("POST", "/api/learn/plan", { hours: Number(data.get("hours")), weeks: Math.round(Number(data.get("weeks"))), deep: data.get("deep") === "on", ...(several ? { parts: data.getAll("part") } : {}) }));
      window.scrollTo(0, 0);
    } catch (e) {
      toast(e.message, "error");
    }
  };
  const clear = $("#plan-clear");
  if (clear)
    clear.onclick = async () => {
      try {
        renderPlan(await api("POST", "/api/learn/plan", { clear: true }));
      } catch (e) {
        toast(e.message, "error");
      }
    };
}

// ----------------------------------------------------------------------------- placement check

async function showPlacement(part = "") {
  showView("learn");
  const box = $("#learn");
  box.innerHTML = `<p class="muted">Loading…</p>`;
  document.title = "Placement check — Training Gym";
  L.lesson = null;
  let v;
  try {
    v = await api("GET", `/api/learn/placement${part ? `/${encodeURIComponent(part)}` : ""}`);
  } catch (e) {
    box.innerHTML = `<p class="crumbs"><a href="#learn">Learn</a></p><p class="lock">${esc(e.message)}</p>`;
    return;
  }
  if (v.taken) return renderPlacementResult(v);
  const n = v.modules.reduce((sum, m) => sum + m.total, 0);
  box.innerHTML = `<p class="crumbs"><a href="#learn">Learn</a> › Placement check</p><h1>Where should you start?</h1>
    ${v.part.sets_level ? "" : `<p class="muted">This check covers one part of the course: ${esc(v.part.title)}.</p>`}
    <section class="card">
      <p>${n} short questions, two or three per module, in course order. About ${Math.max(2, Math.round(n * 0.8))} minutes.</p>
      <ul>
        <li>One try each. <b>"I do not know yet"</b> is a good answer: it sends you to the lesson that teaches it.</li>
        <li>It stops early once the questions get ahead of you.</li>
        <li>The result is a proposal: which modules to skip, which to open as a quick check, and which to study in full. You can change every line of it, now or later.</li>
      </ul>
      <p class="muted small">Three questions cannot prove that you know a module. This is a shortcut for routing, not a test of you.</p>
      <p><button class="primary" id="pl-start">Start</button> <a class="button" href="#learn">Not now</a></p>
    </section>`;
  $("#pl-start").onclick = () => startPlacement(v.part.id);
}

async function startPlacement(part) {
  let r;
  try {
    r = await api("POST", "/api/learn/placement/start", { part });
  } catch (e) {
    toast(e.message, "error");
    return;
  }
  L.review = { items: r.items, i: 0 };
  renderPlacementItem();
}

function renderPlacementItem() {
  const run = L.review;
  const box = $("#learn");
  box.innerHTML = "";
  box.append(el("p", "crumbs", `<a href="#learn">Learn</a> › Placement check`));
  if (!run.items.length) {
    box.append(el("h1", "", "Placement check"), el("p", "muted", "There are no placement questions yet."));
    return;
  }
  const item = run.items[run.i];
  const last = run.i === run.items.length - 1;
  box.append(el("h1", "", `Placement · question ${run.i + 1} of ${run.items.length}`));
  box.append(el("p", "muted", `${esc(item.module.title)}. One try.`));
  const next = el("div", "lb-actions");
  const forward = () => {
    if (last || run.enough) return finishPlacement();
    run.i += 1;
    renderPlacementItem();
  };
  const send = async (b, payload) => {
    const r = await api("POST", "/api/learn/placement/answer", { module: item.module.id, key: b.key, ...payload });
    run.enough = r.enough;
    return r;
  };
  next.innerHTML = `<button id="pl-skip">I do not know yet</button><button class="link" id="pl-stop">Stop here and see the result</button>`;
  next.querySelector("#pl-skip").onclick = async () => {
    try {
      await send(item.block, { dont_know: true });
      forward();
    } catch (e) {
      toast(e.message, "error");
    }
  };
  next.querySelector("#pl-stop").onclick = finishPlacement;
  const ctx = {
    lessonId: null,
    review: true,
    level: "standard",
    send,
    onUpdate: () => {
      next.innerHTML = run.enough
        ? `<span>That is enough to place you: the next modules are for studying, not for guessing.</span><button class="primary">See the result</button>`
        : `<button class="primary">${last ? "See the result" : "Next question"}</button>`;
      const btn = next.querySelector("button");
      btn.onclick = forward;
      btn.focus();
    },
  };
  box.append(blockNode(item.block, ctx), next);
  $("#view-learn").scrollTop = 0;
}

async function finishPlacement() {
  try {
    renderPlacementResult(await api("POST", "/api/learn/placement/finish", {}));
  } catch (e) {
    toast(e.message, "error");
  }
}

function renderPlacementResult(v) {
  const box = $("#learn");
  const score = (m) => (!m.total ? "no questions" : m.answered < m.total ? (m.answered ? `${m.right} of ${m.answered} right, then stopped` : "not asked") : `${m.right} of ${m.total} right`);
  const level = v.applied && v.current_level ? v.current_level : v.level;
  box.innerHTML = `<p class="crumbs"><a href="#learn">Learn</a> › Placement check</p><h1>Your starting plan</h1>
    <p class="muted">${v.applied ? `You are using this plan since ${fmtDate(v.applied)}.` : "A proposal from your answers."} Change any line: you know yourself better than a handful of questions does.</p>
    <section class="card"><h2>Modules</h2>
      <table class="plan"><thead><tr><th>Module</th><th>Your answers</th><th>How its lessons open</th></tr></thead><tbody>
      ${v.modules
        .map(
          (m) => `<tr><td><b>${esc(m.title)}</b><div class="muted small">${plural(m.lessons, "lesson")} · ${m.minutes} min</div></td>
            <td>${score(m)}</td>
            <td><div class="seg" role="radiogroup" aria-label="How the lessons of ${esc(m.title)} open">${v.modes
              .map((mode) => `<label><input type="radio" name="plan-${esc(m.id)}" value="${mode.id}"${mode.id === m.mode ? " checked" : ""}><span>${esc(mode.label)}${mode.id === m.proposed && m.answered ? ` <small>suggested</small>` : ""}</span></label>`)
              .join("")}</div></td></tr>`,
        )
        .join("")}
      </tbody></table>
      <p class="muted small"><b>Check first</b> opens a lesson as its questions and its exercise; get them right and it counts as tested out.
      <b>Skip</b> only passes over lessons you have not started, and each stays one click away on the course map.</p>
    </section>
    <section class="card"${v.part.sets_level ? "" : " hidden"}><h2>Level</h2>
      <div class="levels">${v.levels
        .map((lv) => `<label class="level-pick"><input type="radio" name="plan-level" value="${lv.id}"${lv.id === level ? " checked" : ""}><span><b>${esc(lv.label)}</b>${lv.id === v.level ? ` <span class="chip">suggested</span>` : ""}<br><span class="muted small">${esc(lv.about)}</span></span></label>`)
        .join("")}</div>
    </section>
    <p class="lesson-nav"><button class="primary" id="pl-apply">Use this plan</button>
      <a class="button" href="#learn">Leave things as they are</a>
      <button class="link" id="pl-again">Take the check again</button></p>`;
  $("#pl-apply").onclick = async () => {
    const plan = {};
    v.modules.forEach((m) => {
      const picked = box.querySelector(`input[name="plan-${CSS.escape(m.id)}"]:checked`);
      plan[m.id] = picked ? picked.value : "study";
    });
    const picked = box.querySelector(`input[name="plan-level"]:checked`);
    try {
      await api("POST", "/api/learn/placement/apply", { part: v.part.id, plan, level: picked ? picked.value : v.level });
      toast("Plan saved ✓");
      location.hash = "#learn";
    } catch (e) {
      toast(e.message, "error");
    }
  };
  $("#pl-again").onclick = () => startPlacement(v.part.id);
  $("#view-learn").scrollTop = 0;
}

// ----------------------------------------------------------------------------- mixed practice: which technique fits?

async function showPatterns() {
  showView("learn");
  const box = $("#learn");
  box.innerHTML = `<p class="muted">Loading…</p>`;
  document.title = "Which technique fits? — Training Gym";
  L.lesson = null;
  let r;
  try {
    r = await api("POST", "/api/learn/patterns/start", {});
  } catch (e) {
    box.innerHTML = `<p class="crumbs"><a href="#learn">Learn</a></p><p class="lock">${esc(e.message)}</p>`;
    return;
  }
  L.review = { items: r.items, i: 0, right: 0, missed: [] };
  renderPatternItem();
}

function renderPatternItem() {
  const run = L.review;
  const box = $("#learn");
  box.innerHTML = "";
  box.append(el("p", "crumbs", `<a href="#learn">Learn</a> › Mixed practice`));
  if (!run.items.length) {
    box.append(
      el("h1", "", "Which technique fits?"),
      el("p", "muted", "This practice mixes short problems from different lessons and asks which technique each one needs. It opens once you have finished lessons on at least two techniques."),
      el("p", "", `<a class="button primary" href="#learn">Back to the course map</a>`),
    );
    return;
  }
  const item = run.items[run.i];
  const last = run.i === run.items.length - 1;
  box.append(el("h1", "", `Which technique fits? · ${run.i + 1} of ${run.items.length}`));
  box.append(el("p", "muted", "Read the problem and choose a plan. Do not solve it. One try: the feedback on every option is the lesson here."));
  const next = el("div", "lb-actions");
  next.hidden = true;
  const ctx = {
    lessonId: null,
    review: true,
    level: "standard",
    send: (b, payload) => api("POST", "/api/learn/patterns/answer", { key: b.key, ...payload }),
    onUpdate: (r) => {
      if (r.correct) run.right += 1;
      else run.missed.push(r.lesson);
      next.hidden = false;
      next.innerHTML = `<span class="muted small">From the lesson <a href="#learn/${esc(r.lesson.id)}">${esc(r.lesson.title)}</a>.</span>
        <button class="primary">${last ? "Finish" : "Next problem"}</button>`;
      const btn = next.querySelector("button");
      btn.onclick = () => {
        if (last) return finishPatterns();
        run.i += 1;
        renderPatternItem();
      };
      btn.focus();
    },
  };
  box.append(blockNode(item.block, ctx), next);
  $("#view-learn").scrollTop = 0;
}

function finishPatterns() {
  const run = L.review;
  const seen = new Set();
  const again = run.missed.filter((x) => !seen.has(x.id) && seen.add(x.id));
  $("#learn").innerHTML = `<p class="crumbs"><a href="#learn">Learn</a> › Mixed practice</p>
    <h1>Done · ${run.right} of ${run.items.length} right</h1>
    <section class="card">${
      again.length
        ? `<p>The ones you missed come back first next time. Their lessons say how to recognise them:</p>
           <ul class="todos">${again.map((x) => `<li class="todo"><span class="check">↻</span><a href="#learn/${esc(x.id)}">${esc(x.title)}</a></li>`).join("")}</ul>`
        : `<p>All recognised. New problems join as you finish more lessons.</p>`
    }</section>
    <p class="lesson-nav"><a class="button primary" href="#learn">Back to the course map</a> <a class="button" href="#learn/patterns" id="pt-again">Another round</a></p>`;
  $("#pt-again").onclick = (e) => {
    e.preventDefault();
    showPatterns();
  };
}

// ----------------------------------------------------------------------------- lesson reviews

async function showLessonReview() {
  showView("learn");
  const box = $("#learn");
  box.innerHTML = `<p class="muted">Loading…</p>`;
  let r;
  try {
    r = await api("POST", "/api/learn/review/start", {});
  } catch (e) {
    box.innerHTML = `<p class="crumbs"><a href="#learn">Learn</a></p><p class="lock">${esc(e.message)}</p>`;
    return;
  }
  document.title = "Lesson review — Training Gym";
  L.lesson = null;
  L.review = { items: r.items, i: 0, right: 0 };
  renderReviewItem();
}

function renderReviewItem() {
  const rv = L.review;
  const box = $("#learn");
  box.innerHTML = "";
  box.append(el("p", "crumbs", `<a href="#learn">Learn</a> › Review`));
  if (!rv.items.length) {
    box.append(el("h1", "", "Lesson review"), el("p", "muted", "No lesson is due for review. Questions come back 3, 7, 21 and 60 days after you finish a lesson."));
    return;
  }
  const item = rv.items[rv.i];
  box.append(el("h1", "", `Review · question ${rv.i + 1} of ${rv.items.length}`));
  box.append(el("p", "muted", `From <a href="#learn/${esc(item.lesson.id)}">${esc(item.lesson.title)}</a>. One try, no notes: finding out what you still know is the point.`));
  const next = el("div", "lb-actions");
  next.hidden = true;
  const last = rv.i === rv.items.length - 1;
  next.innerHTML = `<button class="primary">${last ? "Finish the review" : "Next question"}</button>`;
  next.querySelector("button").onclick = () => {
    if (last) return finishReview();
    rv.i += 1;
    renderReviewItem();
  };
  const ctx = {
    lessonId: item.lesson.id,
    review: true,
    level: "standard",
    onUpdate: (r) => {
      if (r.correct) rv.right += 1;
      next.hidden = false;
      next.querySelector("button").focus();
    },
  };
  box.append(blockNode(item.block, ctx), next);
  $("#view-learn").scrollTop = 0;
}

async function finishReview() {
  const rv = L.review;
  const box = $("#learn");
  let r;
  try {
    r = await api("POST", "/api/learn/review/finish", {});
  } catch (e) {
    toast(e.message, "error");
    return;
  }
  box.innerHTML = `<p class="crumbs"><a href="#learn">Learn</a> › Review</p><h1>Review done · ${rv.right}/${rv.items.length} right</h1>
    <section class="card"><ul class="todos">${r.lessons
      .map(
        (x) =>
          `<li class="todo"><span class="check">${x.right === x.total ? "✓" : "↻"}</span><a href="#learn/${esc(x.id)}">${esc(x.title)}</a>
           <span class="muted small">${x.right}/${x.total} right · back on ${x.next ? fmtDate(x.next) : "-"}${x.right === x.total ? "" : " · reread the part you missed"}</span></li>`,
      )
      .join("")}</ul></section>
    <p><a class="button primary" href="#learn">Back to the course map</a></p>`;
}

async function routeLearn(parts) {
  if (!parts.length) return showLearn();
  if (parts[0] === "review") return showLessonReview();
  if (parts[0] === "placement") return showPlacement(parts[1] || "");
  if (parts[0] === "patterns") return showPatterns();
  if (parts[0] === "plan") return showPlan();
  return showLesson(parts[0], parts[1] === "full" ? "lesson" : parts[1] === "check" ? "check" : undefined);
}
