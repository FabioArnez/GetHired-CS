"use strict";

// training-gym GUI. Talks to gymlib/webapp.py; all progress logic lives on the server (gymlib/service.py).

const TOKEN = window.GYM_TOKEN;
const $ = (sel) => document.querySelector(sel);
const ICON = { new: "·", progress: "…", solved: "✓", due: "↻", missing: "·", broken: "!" };
const STATUS_TEXT = { new: "new", progress: "in progress", solved: "solved", due: "due for a redo", missing: "new", broken: "broken" };
const DATE = { weekday: "short", day: "numeric", month: "short" };

const S = {
  list: null, // {tracks, exercises}
  ids: new Map(), // exercise id without its language -> id in the language in use (for linkify)
  lang: "python", // the language in use
  detail: null, // the open exercise
  hash: null, // hash of the file content we last loaded or saved
  dirty: false,
  loading: false,
  editor: null,
  startedAt: null, // ms timestamp when the clock started, null when not running
  autoStarting: false,
  busy: false,
  trying: false,
  saveChain: Promise.resolve(),
  openTracks: new Set(),
  panelTab: "problem",
  sideMode: "exercises", // what the sidebar lists: "exercises" or "lessons"
  filters: { exercises: "", lessons: "" }, // the filter of the list that is not shown
  bottomTab: "results",
  guides: null,
  guideFor: null,
  codeTab: { inUse: "python", shown: "python" }, // the language shown in blocks that have several
  side: null, // the cheat sheet beside a lesson: {id, cheatsheet}
  tryLog: [],
  tryHistory: [],
  tryPos: 0,
  notesTimer: null,
  mock: null, // the running mock round (from /api/mock)
  quiz: { topic: "", core: false, card: null, shown: false, asked: 0, right: 0, exclude: [] },
  cheat: { sheets: null, key: null, keyFor: null, query: "", results: null, seq: 0, timer: null, host: null, scroll: 0 },
};

// ----------------------------------------------------------------------------- helpers

async function api(method, path, body) {
  const res = await fetch(path, {
    method,
    headers: { "X-Gym-Token": TOKEN, "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  let data = {};
  try {
    data = await res.json();
  } catch (_) {
    /* empty body */
  }
  if (!res.ok) {
    const err = new Error(data.error || `${res.status} ${res.statusText}`);
    err.status = res.status;
    throw err;
  }
  return data;
}

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

if (window.marked) {
  // Problem statements are plain text with Markdown-ish formatting: show any raw HTML literally.
  window.marked.use({ renderer: { html: (html) => esc(typeof html === "string" ? html : html.text) } });
}
function md(text) {
  // Lines such as "Why it matters: ..." or "Similar: ..." start a new line instead of merging into one paragraph.
  const src = (text || "").replace(/\n(?=[A-Z][A-Za-z ]{1,30}: )/g, "  \n");
  return window.marked ? window.marked.parse(src, { mangle: false, headerIds: false }) : `<pre>${esc(text)}</pre>`;
}

// Markdown with LaTeX: protect $...$ and $$...$$ from the Markdown parser, then let KaTeX render them.
function mdMath(text) {
  const maths = [];
  const src = (text || "").replace(/\$\$([\s\S]+?)\$\$|\$([^$\n]+?)\$/g, (m) => {
    maths.push(m);
    return `@@MATH${maths.length - 1}@@`;
  });
  return md(src).replace(/@@MATH(\d+)@@/g, (_, i) => esc(maths[Number(i)]));
}
function renderMath(el) {
  if (window.renderMathInElement) {
    window.renderMathInElement(el, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "$", right: "$", display: false },
      ],
      throwOnError: false,
    });
  }
}

// ----------------------------------------------------------------------------- syntax colours in rendered Markdown

// Code in Markdown (problem statements, hints, guides, cheat sheets, Notes, flashcards) is coloured with the editor's
// own tokenizers, run over plain text (no editor needed); ```bash blocks and shell commands get a small shell
// colouring. Colours are the --tk-* tokens in style.css, for light and dark themes.
const LANGS = {
  python: { name: "Python", mode: { name: "python", version: 3 } },
  cpp: { name: "C++", mode: "text/x-c++src" },
  rust: { name: "Rust", mode: "rust" },
};
const FENCES = { py: "python", python: "python", python3: "python", cpp: "cpp", "c++": "cpp", rust: "rust", rs: "rust" };
const MODES = {};
if (window.CodeMirror) for (const [k, v] of Object.entries(LANGS)) MODES[k] = CodeMirror.getMode({ indentUnit: 4 }, v.mode);
const PY_ATOMS = new Set(["True", "False", "None", "Ellipsis", "NotImplemented"]);
const SHELL_LANGS = new Set(["bash", "sh", "shell", "zsh", "console"]);
const DIAGRAM = /[←-⇿─-◿]/; // arrows and box drawing: an ASCII-art diagram, not code
const SHELL_CMD = /^(?:\.venv\/\S+|python3?|uv|pip|pytest|git|cd|ls|[A-Z][A-Z0-9_]*=\S*)(?:\s|$)/;
const PATH_LIKE = /^[\w.-]*\/[\w./-]*$/;

const span = (cls, text) => (cls ? `<span class="${cls}">${esc(text)}</span>` : esc(text));

// The same code in several languages, one block after another, becomes one block with a tab for each. It opens in the
// language in use; a click on a tab changes every such block, and the choice stays until the language in use changes.
function codeTabs(root) {
  const inUse = S.detail ? S.detail.lang : S.lang;
  if (S.codeTab.inUse !== inUse) S.codeTab = { inUse, shown: inUse };
  const langOf = (pre) => {
    const m = pre && pre.tagName === "PRE" && pre.firstElementChild && pre.firstElementChild.className.match(/language-(\w+)/);
    return m && LANGS[m[1]] ? m[1] : null;
  };
  root.querySelectorAll("pre").forEach((first) => {
    if (first.closest(".codetabs") || langOf(first) !== "python") return;
    const blocks = [first];
    for (let next = first.nextElementSibling; langOf(next) && !blocks.some((x) => langOf(x) === langOf(next)); next = next.nextElementSibling) blocks.push(next);
    if (blocks.length < 2) return;
    const box = document.createElement("div");
    box.className = "codetabs";
    const bar = document.createElement("div");
    bar.className = "codetabs-bar seg";
    bar.setAttribute("role", "group");
    bar.setAttribute("aria-label", "Language of this code");
    first.before(box);
    box.append(bar, ...blocks);
    blocks.forEach((pre) => {
      const b = document.createElement("button");
      b.dataset.lang = pre.dataset.lang = langOf(pre);
      b.textContent = LANGS[b.dataset.lang].name;
      b.onclick = () => {
        const before = bar.getBoundingClientRect().top;
        S.codeTab.shown = b.dataset.lang;
        showCodeTabs(document);
        let scroller = bar.parentElement; // blocks above may have changed their height: keep this one where it was
        while (scroller && !(scroller.scrollHeight > scroller.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(scroller).overflowY))) scroller = scroller.parentElement;
        (scroller || document.scrollingElement).scrollTop += bar.getBoundingClientRect().top - before;
      };
      bar.append(b);
    });
  });
  showCodeTabs(root);
}
function showCodeTabs(root) {
  root.querySelectorAll(".codetabs").forEach((box) => {
    const pres = [...box.querySelectorAll("pre")];
    const shown = pres.some((p) => p.dataset.lang === S.codeTab.shown) ? S.codeTab.shown : "python";
    pres.forEach((p) => (p.hidden = p.dataset.lang !== shown));
    box.querySelectorAll("button").forEach((b) => {
      b.classList.toggle("active", b.dataset.lang === shown);
      b.setAttribute("aria-pressed", String(b.dataset.lang === shown));
    });
  });
}
function codeHtml(text, lang = "python") {
  const mode = MODES[lang] || MODES.python;
  const python = mode === MODES.python;
  const state = CodeMirror.startState(mode);
  return text
    .split("\n")
    .map((line) => {
      const stream = new CodeMirror.StringStream(line, 4);
      if (!line && mode.blankLine) mode.blankLine(state);
      let html = "";
      while (!stream.eol()) {
        let style = mode.token(stream, state);
        if (stream.pos === stream.start) stream.next(); // a mode must always advance; never loop forever
        const tok = stream.current();
        stream.start = stream.pos;
        if (style === "comment" && tok.startsWith("# ->")) {
          const m = tok.match(/^(# -> .*?)(\s{2,}.*)?$/); // "# -> value  note": the value stands out
          html += span("tk-output", m[1]) + (m[2] ? span("tk-comment", m[2]) : "");
          continue;
        }
        if (python && style === "keyword" && PY_ATOMS.has(tok)) style = "atom";
        else if (style === "error") style = null; // fragments often have unbalanced brackets
        else if ((style === "variable" || style === "property" || (!style && /^\w+$/.test(tok))) && line[stream.pos] === "(") style = "call";
        html += span(style ? style.split(" ").map((st) => `tk-${st}`).join(" ") : "", tok);
      }
      return html;
    })
    .join("\n");
}

function shHtml(text) {
  return text
    .split("\n")
    .map((line) => {
      let cmd = true;
      return line.replace(/\s+|#.*$|"(?:[^"\\]|\\.)*"?|'[^']*'?|\|\||&&|[|;]|[^\s"'|;&]+/g, (t) => {
        if (/^\s/.test(t)) return t;
        if (t[0] === "#") return span("tk-comment", t);
        if (t[0] === '"' || t[0] === "'") return span("tk-string", t);
        if (/^(\|\|?|&&|;)$/.test(t)) {
          cmd = true;
          return span("tk-operator", t);
        }
        if (/^[A-Za-z_]\w*=/.test(t)) return span("tk-variable-2", t); // VAR=value before a command
        if (cmd) {
          cmd = false;
          return span("tk-def", t);
        }
        if (t[0] === "-") return span("tk-number", t);
        return esc(t);
      });
    })
    .join("\n");
}

// `home`: the language of inline code and of blocks that do not name one.
function colorCode(root, home = "python") {
  if (!root || !MODES.python) return;
  root.querySelectorAll("code:not(.hl)").forEach((el) => {
    const text = el.textContent;
    const block = el.parentElement && el.parentElement.tagName === "PRE";
    const lang = ((el.className.match(/language-([\w+-]+)/) || [])[1] || "").toLowerCase();
    let html = null;
    try {
      if (block) {
        // the gym's languages, and untagged blocks unless they are diagrams; any other language stays plain
        if (SHELL_LANGS.has(lang)) html = shHtml(text);
        else if (FENCES[lang]) html = codeHtml(text, FENCES[lang]);
        else if (!lang && !DIAGRAM.test(text)) html = codeHtml(text, home);
      } else if (/^#include\b/.test(text)) html = codeHtml(text, "cpp"); // in Python it would be a comment
      else if (SHELL_CMD.test(text)) html = shHtml(text);
      else if (!PATH_LIKE.test(text)) html = codeHtml(text, home);
    } catch (_) {
      html = null; // leave the code plain rather than break the page
    }
    if (html !== null) el.innerHTML = html;
    el.classList.add("hl");
  });
}

// Markdown just rendered into `root`: colour its code, then link exercise ids.
function enhance(root, home) {
  if (root.closest("#guide")) codeTabs(root); // lessons may put two languages side by side on purpose
  colorCode(root, home);
  linkify(root);
  linkGiven(root);
}

// ----------------------------------------------------------------------------- what the gym gives (gymlib/given.py)

// How a text refers to the gym's own file of a language; such a mention opens what the file contains.
const GIVEN = { "gym.hpp": "cpp", '#include "gym.hpp"': "cpp", "use gym::*;": "rust", "use gym::*": "rust" };
const givenLink = (lang, label) => `<button type="button" class="link" data-given="${lang}">${label || (lang === "cpp" ? "What gym.hpp gives you" : "What the gym gives you in Rust")}</button>`;

function linkGiven(root) {
  if (root.closest("#given")) return;
  root.querySelectorAll("code").forEach((c) => {
    const lang = GIVEN[c.textContent];
    if (!lang || c.closest("pre, a, button, summary")) return;
    const b = document.createElement("button");
    b.type = "button";
    b.className = "link given";
    b.dataset.given = lang;
    b.title = "See what it contains";
    c.replaceWith(b);
    b.append(c);
  });
}

async function showGiven(lang) {
  try {
    const g = await api("GET", `/api/given/${lang}`);
    $("#given-title").textContent = lang === "cpp" ? "What gym.hpp gives you" : "What the gym gives you in Rust";
    $("#given-text").innerHTML = md(g.text);
    enhance($("#given-text"), lang);
    $("#given-label").innerHTML = `The code itself, from <code>${esc(g.path)}</code>`;
    $("#given-code").replaceChildren(...g.parts.flatMap((x) => [el("h4", "cmp-label", esc(x.title)), codeBox(x.code, lang)]));
    $("#given").showModal();
    $("#given").scrollTop = 0;
  } catch (e) {
    toast(e.message, "error");
  }
}

// Turn exercise ids in rendered text (e.g. "see alg14") into links.
function linkify(root) {
  if (!root || !S.ids.size) return;
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode: (n) => (n.parentElement.closest("a, textarea, .CodeMirror") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT),
  });
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  for (const node of nodes) {
    const text = node.nodeValue;
    const re = /\b([a-z]{2,3}\d{2})\b/g;
    let m;
    let last = 0;
    const frag = document.createDocumentFragment();
    while ((m = re.exec(text))) {
      if (!S.ids.has(m[1])) continue;
      frag.append(text.slice(last, m.index));
      const a = document.createElement("a");
      a.href = `#${S.ids.get(m[1])}`;
      a.className = "exlink";
      a.textContent = m[1];
      frag.append(a);
      last = m.index + m[1].length;
    }
    if (last === 0) continue;
    frag.append(text.slice(last));
    node.replaceWith(frag);
  }
}

// "alg01@cpp" is the C++ version of alg01: show the id, and name the language when it is not Python.
const baseId = (id) => id.split("@")[0];
const idHtml = (id) => {
  const [base, lang] = id.split("@");
  return `<b>${esc(base)}</b>${lang ? ` <span class="chip">${esc((LANGS[lang] || { name: lang }).name)}</span>` : ""}`;
};
const fmt = (sec) => `${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, "0")}`;
const niceGroup = (g) => g.replace(/^\d+_/, "").replace(/_/g, " ");
const niceTest = (n) => n.replace(/^test_/, "").replace(/_/g, " ");
const fmtDate = (iso) => new Date(iso).toLocaleDateString(undefined, DATE);

let toastTimer;
function toast(msg, kind = "") {
  const t = $("#toast");
  t.textContent = msg;
  t.className = "toast " + kind;
  t.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (t.hidden = true), kind === "error" ? 7000 : 2500);
}

function confirmDlg(title, bodyHtml, okLabel = "OK") {
  const dlg = $("#confirm");
  $("#confirm-title").textContent = title;
  $("#confirm-body").innerHTML = bodyHtml;
  $("#confirm-ok").textContent = okLabel;
  return new Promise((resolve) => {
    dlg.returnValue = "";
    dlg.addEventListener("close", () => resolve(dlg.returnValue === "ok"), { once: true });
    dlg.showModal();
  });
}

function closeDialogs() {
  document.querySelectorAll("dialog[open]").forEach((d) => d.close("cancel"));
}

// ----------------------------------------------------------------------------- editor

const DARK = window.matchMedia ? matchMedia("(prefers-color-scheme: dark)") : { matches: false };
const editorTheme = () => (DARK.matches ? "material-darker" : "default");

function initEditor() {
  const ta = $("#editor");
  if (DARK.addEventListener)
    DARK.addEventListener("change", () => document.querySelectorAll(".CodeMirror").forEach((x) => x.CodeMirror.setOption("theme", editorTheme())));
  if (window.CodeMirror) {
    S.editor = CodeMirror.fromTextArea(ta, {
      mode: "python",
      theme: editorTheme(),
      lineNumbers: true,
      indentUnit: 4,
      tabSize: 4,
      indentWithTabs: false,
      matchBrackets: true,
      extraKeys: {
        "Ctrl-S": () => save(false),
        "Cmd-S": () => save(false),
        "Ctrl-Enter": () => runTests(),
        "Cmd-Enter": () => runTests(),
        Tab: (cm) => (cm.somethingSelected() ? cm.indentSelection("add") : cm.replaceSelection("    ", "end")),
        "Shift-Tab": (cm) => cm.indentSelection("subtract"),
        "Cmd-/": (cm) => toggleComment(cm, S.detail && S.detail.lang),
        "Ctrl-/": (cm) => toggleComment(cm, S.detail && S.detail.lang),
      },
    });
    S.editor.on("change", onEdit);
    S.editor.on("change", (cm, change) => dropMarks(change.from.line, change.to.line));
    // CodeMirror only re-measures on window resizes; dragging a sidebar resizes the editor too.
    new ResizeObserver(() => S.editor.refresh()).observe($(".editor-wrap"));
  } else {
    // Offline fallback: a plain textarea (the CDN editor could not be loaded).
    ta.addEventListener("input", onEdit);
    ta.addEventListener("keydown", (e) => {
      if (e.key === "Tab") {
        e.preventDefault();
        ta.setRangeText("    ", ta.selectionStart, ta.selectionEnd, "end");
        onEdit();
      }
    });
  }
}

// Comment the selected lines out, or back in when they all are comments.
function toggleComment(cm, lang = "python") {
  const sign = lang === "python" ? "#" : "//";
  const from = cm.getCursor("from");
  const to = cm.getCursor("to");
  const last = to.line > from.line && to.ch === 0 ? to.line - 1 : to.line; // the line after a selection of whole lines
  const lines = [];
  for (let n = from.line; n <= last; n++) if (cm.getLine(n).trim() || from.line === last) lines.push(n);
  const indent = (n) => cm.getLine(n).match(/^\s*/)[0].length;
  const off = lines.length && lines.every((n) => cm.getLine(n).trimStart().startsWith(sign));
  const at = Math.min(...lines.map(indent));
  cm.operation(() =>
    lines.forEach((n) => {
      if (!off) return cm.replaceRange(`${sign} `, { line: n, ch: at }, undefined, "+comment");
      const start = indent(n);
      const end = start + sign.length + (cm.getLine(n)[start + sign.length] === " " ? 1 : 0);
      return cm.replaceRange("", { line: n, ch: start }, { line: n, ch: end }, "+comment");
    }),
  );
}

// ----------------------------------------------------------------------------- errors, at their line

const fileName = () => S.detail.path.split("/").pop();
const inFile = () => fileName().replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

// What a compiler, Python or a crash says about lines of the learner's file: [{ line, col, text }], first things first.
function errorPlaces(r) {
  const out = [];
  const add = (line, col, text) => {
    if (!out.some((x) => x.line === line)) out.push({ line, col, text: text.trim() });
  };
  if (r.compile_error) {
    const here = new RegExp(`^(?:\\S*/)?${inFile()}:(\\d+):(\\d+): (?:fatal error|error|\\w*Error): (.*)$`); // C++ and Python
    const arrow = new RegExp(`^\\s*--> (?:\\S*/)?${inFile()}:(\\d+):(\\d+)$`); // Rust: the line under the message
    let said = null;
    for (const line of r.compile_error.split("\n")) {
      let m = line.match(/^(error|warning|note|help)(?:\[\w+\])?: (.*)$/);
      if (m) said = m[1] === "error" ? m[2] : null;
      if ((m = line.match(here))) add(+m[1], +m[2], m[3]);
      else if (said && (m = line.match(arrow))) {
        add(+m[1], +m[2], said);
        said = null;
      }
    }
    return out.slice(0, 5);
  }
  const failed = (r.cases || []).find((c) => c.outcome === "fail" && c.call && c.call.raised);
  if (failed) {
    const text = `${failed.details}\n${failed.message}`;
    const places = [...text.matchAll(new RegExp(`${inFile()}:(\\d+)|line (\\d+) of ${inFile()}`, "g"))];
    if (places.length) add(+(places[places.length - 1][1] || places[places.length - 1][2]), 1, failed.call.raised);
  }
  return out;
}

function clearMarks() {
  (S.marks || []).forEach((m) => {
    S.editor.removeLineClass(m.handle, "background", "line-error");
    m.widget.clear();
  });
  S.marks = [];
}

function dropMarks(from, to) {
  // the line was changed, so what was said about it may no longer be true
  S.marks = (S.marks || []).filter((m) => {
    const n = S.editor.getLineNumber(m.handle);
    if (n !== null && (n < from || n > to)) return true;
    S.editor.removeLineClass(m.handle, "background", "line-error");
    m.widget.clear();
    return false;
  });
}

function markErrors(r) {
  if (!S.editor) return;
  clearMarks();
  for (const x of errorPlaces(r)) {
    if (x.line > S.editor.lineCount()) continue;
    const note = document.createElement("div");
    note.className = "line-note";
    note.textContent = x.text;
    const handle = S.editor.addLineClass(x.line - 1, "background", "line-error");
    S.marks.push({ handle, widget: S.editor.addLineWidget(x.line - 1, note, { coverGutter: false }) });
  }
}

// Places such as "alg01_two_sum.cpp:3:14" in messages become links to the line in the editor.
function linkPlaces(root) {
  if (!S.editor || !S.detail) return;
  const place = new RegExp(`(?:[\\w./-]*/)?${inFile()}(?:", line |:)(\\d+)(?::(\\d+))?|line (\\d+) of ${inFile()}`, "g");
  root.querySelectorAll("pre, .failed-call code").forEach((box) => {
    const walker = document.createTreeWalker(box, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    for (const node of nodes) {
      const parts = [];
      let last = 0;
      for (const m of node.nodeValue.matchAll(place)) {
        const go = document.createElement("button");
        go.className = "link goto";
        go.textContent = m[0];
        go.title = "Go to this line in the editor";
        go.onclick = () => goToLine(+(m[1] || m[3]), +(m[2] || 1));
        parts.push(node.nodeValue.slice(last, m.index), go);
        last = m.index + m[0].length;
      }
      if (parts.length) node.replaceWith(...parts, node.nodeValue.slice(last));
    }
  });
}

function goToLine(line, col = 1) {
  const at = { line: Math.min(line, S.editor.lineCount()) - 1, ch: Math.max(0, col - 1) };
  S.editor.setCursor(at);
  S.editor.scrollIntoView(at, 80);
  S.editor.focus();
}

const getCode = () => (S.editor ? S.editor.getValue() : $("#editor").value);

function foldDocstring(cm) {
  // The problem statement is in the right panel: fold the module docstring so the code is visible.
  if (!cm || !cm.foldCode) return;
  const lines = cm.getValue().split("\n");
  if (!/^[rRbBuU]?"""/.test(lines[0] || "")) return;
  const end = lines.findIndex((l, i) => i > 0 && l.trimEnd().endsWith('"""'));
  if (end < 2) return;
  const widget = document.createElement("span");
  widget.className = "CodeMirror-foldmarker";
  widget.textContent = `""" problem statement (${end + 1} lines, shown on the right) — click to expand """`;
  cm.foldCode(CodeMirror.Pos(0, 0), {
    rangeFinder: () => ({ from: CodeMirror.Pos(0, 0), to: CodeMirror.Pos(end, lines[end].length) }),
    widget,
  });
}

function setCode(code) {
  S.loading = true;
  if (S.editor) {
    S.editor.setValue(code);
    S.editor.clearHistory();
    foldDocstring(S.editor);
  } else {
    $("#editor").value = code;
  }
  S.loading = false;
}

let autosaveTimer;
function onEdit() {
  if (S.loading || !S.detail) return;
  if (!S.dirty) {
    S.dirty = true;
    updateButtons();
  }
  autoStart();
  clearTimeout(autosaveTimer);
  autosaveTimer = setTimeout(() => S.dirty && save(true), 1500);
}

function autoStart() {
  if (S.detail && S.startedAt === null && !S.autoStarting) startClock(true);
}

// Saves are chained so an autosave and a manual save never race each other.
function save(silent) {
  S.saveChain = S.saveChain.then(() => doSave(silent)).catch(() => false);
  return S.saveChain;
}

async function doSave(silent) {
  if (!S.detail) return true;
  clearTimeout(autosaveTimer);
  const id = S.detail.id;
  const code = getCode();
  try {
    const r = await api("PUT", `/api/exercise/${id}/code`, { code, base: S.hash });
    if (S.detail && S.detail.id === id) {
      S.hash = r.hash;
      if (getCode() === code) S.dirty = false;
    }
    if (!silent) toast("Saved");
    return true;
  } catch (e) {
    if (e.status !== 409) {
      toast(e.message, "error");
      return false;
    }
    const ok = await confirmDlg(
      "The file changed on disk",
      `<p><code>${esc(S.detail.path)}</code> was changed outside the GUI (in your editor, or by the CLI).</p>
       <p>Overwrite it with the code in this editor?</p>`,
      "Overwrite",
    );
    if (!ok) {
      toast("Not saved. Re-open the exercise to load the file from disk.");
      return false;
    }
    const r = await api("PUT", `/api/exercise/${id}/code`, { code, force: true });
    S.hash = r.hash;
    S.dirty = false;
    toast("Saved");
    return true;
  } finally {
    updateButtons();
  }
}

// ----------------------------------------------------------------------------- clock and hints

function setElapsed(sec) {
  S.startedAt = sec === null || sec === undefined ? null : Date.now() - sec * 1000;
  tick();
}

async function startClock(auto) {
  if (!S.detail || S.startedAt !== null || S.autoStarting) return;
  S.autoStarting = true;
  try {
    await api("POST", `/api/exercise/${S.detail.id}/start`, {});
    setElapsed(0);
    if (!auto) toast("Timer started. Say your plan out loud before you type.");
  } catch (e) {
    toast(e.message, "error");
  } finally {
    S.autoStarting = false;
  }
}

function tick() {
  const d = S.detail;
  if (!d) return;
  const el = $("#timer");
  if (d.untimed) {
    el.textContent = `no clock · about ${d.minutes} min`;
    el.className = "timer idle";
    $("#btn-start").hidden = true;
    return;
  }
  // A first pass may have a longer target (the learner's level in Learn mode); redos use the printed one.
  const target = d.first_pass_minutes || d.minutes;
  el.title = d.first_pass_minutes
    ? `First pass: ${target} min, because this is where you learn the idea. Redos use the ${d.minutes} min target.`
    : "";
  if (S.startedAt === null) {
    el.textContent = d.first_pass_minutes ? `first pass ${target}:00` : `target ${d.minutes}:00`;
    el.className = "timer idle";
    $("#btn-start").hidden = false;
  } else {
    $("#btn-start").hidden = true;
    const sec = Math.max(0, Math.floor((Date.now() - S.startedAt) / 1000));
    el.textContent = `${fmt(sec)} / ${target}:00`;
    el.className = "timer " + (sec > target * 90 ? "over" : sec > target * 60 ? "late" : "");
  }
  updateHintPacing();
}

// Hint k of n is recommended after k/(n+1) of the target time (e.g. 5, 10, 15 min for 3 hints and 20 min).
function hintWait() {
  const d = S.detail;
  if (!d || d.untimed || d.hints.length >= d.hints_total) return 0; // lesson exercises: hints are never held back
  if (S.startedAt === null) return null;
  const due = ((d.hints.length + 1) / (d.hints_total + 1)) * (d.first_pass_minutes || d.minutes) * 60;
  return Math.max(0, Math.ceil(due - (Date.now() - S.startedAt) / 1000));
}

function updateHintPacing() {
  const note = $("#hint-note");
  if (!note) return;
  const w = hintWait();
  if (S.detail && S.detail.untimed) note.textContent = "Try for a few minutes first; then a hint is fine.";
  else note.textContent = w === null ? "Start the timer: hints are paced to the target time." : w > 0 ? `recommended in ${fmt(w)}` : "recommended now";
}

function renderHints() {
  const d = S.detail;
  const box = $("#hints");
  if (d.locked) {
    $("#hint-count").textContent = "";
    box.innerHTML = `<p class="lock">🔒 Hints are locked during the mock interview. Finish the round (Mock interview tab) to unlock them.</p>`;
    return;
  }
  $("#hint-count").textContent = d.hints_total ? `(${d.hints.length}/${d.hints_total})` : "";
  if (!d.hints_total) {
    box.innerHTML = `<p class="muted">This exercise has no hints.</p>`;
    return;
  }
  let html = d.hints.length ? `<ol class="hints">${d.hints.map((h) => `<li class="md">${md(h)}</li>`).join("")}</ol>` : "";
  if (d.hints.length < d.hints_total) {
    html += `<div class="hint-next"><button id="btn-hint">Show hint ${d.hints.length + 1}</button><span id="hint-note" class="muted small"></span></div>`;
  } else {
    html += `<p class="muted small">That was the last hint. Still stuck after 10 more minutes? Read the reference solution, then redo the exercise from a fresh stub in a couple of days.</p>`;
  }
  box.innerHTML = html;
  enhance(box);
  const b = $("#btn-hint");
  if (b) b.onclick = revealHint;
  updateHintPacing();
}

async function revealHint() {
  const d = S.detail;
  const w = hintWait();
  if (w === null || w > 0) {
    const when = w === null ? "once you have worked on the problem for a while" : `in ${fmt(w)}`;
    const ok = await confirmDlg(
      `Show hint ${d.hints.length + 1} now?`,
      `<p>This hint is recommended ${esc(when)}. A few more minutes of struggle is what makes the pattern stick.</p>
       <p class="muted">Tip: the <b>Pattern guide</b> tab often unblocks you without giving the answer away. A pass that used hints comes back for a redo sooner.</p>`,
      "Show it anyway",
    );
    if (!ok) return;
  }
  try {
    const r = await api("POST", `/api/exercise/${d.id}/hint`);
    d.hints = r.hints;
    renderHints();
  } catch (e) {
    toast(e.message, "error");
  }
}

// ----------------------------------------------------------------------------- tabs

function setPanelTab(name) {
  const panel = $("#panel");
  if (S.panelTab === "cheat" && !$("#ptab-cheat").hidden) S.cheat.scroll = panel.scrollTop;
  S.panelTab = name;
  document.querySelectorAll("[data-ptab]").forEach((b) => b.classList.toggle("active", b.dataset.ptab === name));
  for (const n of ["problem", "steps", "guide", "cheat", "mine"]) $(`#ptab-${n}`).hidden = n !== name;
  if (name === "guide") loadGuide();
  if (name === "mine") loadMine();
  if (name === "cheat") return openPanelCheat();
}

function setBottomTab(name) {
  S.bottomTab = name;
  document.querySelectorAll("[data-btab]").forEach((b) => b.classList.toggle("active", b.dataset.btab === name));
  $("#results").hidden = name !== "results";
  $("#try").hidden = name !== "try";
  if (name === "try") $("#try-expr").focus();
}

// ----------------------------------------------------------------------------- steps (interview checklist)

function renderSteps() {
  const d = S.detail;
  const steps = d.notes;
  const updateCount = () => ($("#steps-count").textContent = `${steps.filter((s) => s.done).length}/${steps.length}`);
  updateCount();
  $("#steps").innerHTML =
    `<p class="muted small steps-intro">Interviewers grade the process as much as the code. Work through these out loud; your notes are saved in <code>.gym/notes/${esc(d.id)}.md</code>.</p>` +
    steps
      .map(
        (s, i) => `<div class="step${s.done ? " done" : ""}">
          <label><input type="checkbox" data-k="${s.key}"${s.done ? " checked" : ""}> <b>${i + 1}. ${esc(s.title)}</b></label>
          <div class="muted small">${esc(s.help)}</div>
          <textarea data-k="${s.key}" rows="${Math.max(2, Math.min(8, s.text.split("\n").length + 1))}" placeholder="Your notes…">${esc(s.text)}</textarea>
        </div>`,
      )
      .join("") +
    `<div class="steps-foot"><span id="steps-saved" class="muted small"></span><button class="ghost" id="btn-clear-steps">Clear notes</button></div>`;
  $("#steps").querySelectorAll("input[type=checkbox]").forEach((cb) => {
    cb.onchange = () => {
      steps.find((x) => x.key === cb.dataset.k).done = cb.checked;
      cb.closest(".step").classList.toggle("done", cb.checked);
      updateCount();
      autoStart();
      saveNotesSoon(0);
    };
  });
  $("#steps").querySelectorAll("textarea").forEach((ta) => {
    ta.oninput = () => {
      steps.find((x) => x.key === ta.dataset.k).text = ta.value;
      autoStart();
      saveNotesSoon(800);
    };
  });
  $("#btn-clear-steps").onclick = async () => {
    if (!(await confirmDlg("Clear your notes?", `<p>This empties the checklist and deletes <code>.gym/notes/${esc(d.id)}.md</code>.</p>`, "Clear"))) return;
    steps.forEach((s) => Object.assign(s, { done: false, text: "" }));
    renderSteps();
    saveNotesSoon(0);
  };
}

function saveNotesSoon(ms) {
  clearTimeout(S.notesTimer);
  const id = S.detail.id;
  const steps = S.detail.notes;
  const mark = $("#steps-saved");
  if (mark) mark.textContent = "…";
  S.notesTimer = setTimeout(async () => {
    try {
      await api("PUT", `/api/exercise/${id}/notes`, { steps });
      const el = $("#steps-saved");
      if (el && S.detail && S.detail.id === id) el.textContent = "saved";
    } catch (e) {
      toast(e.message, "error");
    }
  }, ms);
}

// ----------------------------------------------------------------------------- pattern guide

async function loadGuide() {
  const d = S.detail;
  if (d && d.locked) {
    S.guideFor = null;
    $("#guide").innerHTML = `<p class="lock">🔒 The pattern guide is locked during the mock interview.</p>`;
    return;
  }
  if (!d || S.guideFor === d.id) return;
  S.guideFor = d.id;
  $("#guide").innerHTML = `<p class="muted">Loading…</p>`;
  try {
    const r = await api("GET", `/api/exercise/${d.id}/guide`);
    if (!S.detail || S.detail.id !== d.id) return;
    S.guides = r.guides;
    renderGuide(0);
  } catch (e) {
    S.guideFor = null;
    $("#guide").innerHTML = `<p class="muted">${esc(e.message)}</p>`;
  }
}

function renderGuide(i) {
  const gs = S.guides || [];
  const box = $("#guide");
  if (!gs.length) {
    box.innerHTML = `<p class="muted">There is no guide for this track yet.</p>`;
    return;
  }
  const nav = gs.length > 1 ? `<div class="guide-nav">${gs.map((g, k) => `<button class="tab${k === i ? " active" : ""}" data-g="${k}">${esc(g.title)}</button>`).join("")}</div>` : "";
  box.innerHTML = `${nav}<div class="md">${md(gs[i].markdown)}</div><p class="muted small">${esc(gs[i].path)}</p>`;
  box.querySelectorAll("[data-g]").forEach((b) => (b.onclick = () => renderGuide(Number(b.dataset.g))));
  enhance(box);
}

// ----------------------------------------------------------------------------- cheat sheets

// One renderer for the panel tab (#cheat) and the Cheat sheets view (#cheatsheets); only one is visible at a time.
// Searching asks the server, which keeps the matching table rows, list items and code snippets of every sheet.

const CHEAT_WORDS = {
  python: "bisect, sorted, zip",
  algorithms: "window, heap, topological",
  cpp: "unordered_map, sort, priority_queue",
  rust: "entry, BinaryHeap, Option",
  numpy: "einsum, argsort, broadcasting",
  pytorch: "gather, einsum, no_grad",
};
const cheatLocked = () => `<p class="lock">🔒 The cheat sheets are locked during the mock interview.</p>`;

async function openPanelCheat() {
  const d = S.detail || S.side;
  const host = $("#cheat");
  if (!d) return;
  const fresh = S.cheat.keyFor !== d.id; // a new exercise: show the sheet for its track
  if (fresh) S.cheat.keyFor = d.id;
  const same = host.dataset.state === "ready" && host.dataset.sig === `${S.cheat.key}\n${S.cheat.query}`;
  if (!fresh && same && !(S.mock && S.mock.locking)) {
    S.cheat.host = host;
    $("#panel").scrollTop = S.cheat.scroll;
    return;
  }
  S.cheat.scroll = 0;
  await buildCheat(host, fresh ? d.cheatsheet : null);
}

async function showCheatsheets() {
  showView("cheatsheets");
  await buildCheat($("#cheat-view"), null);
}

// The cheat sheet beside a lesson: the panel of the exercises with that one tab, so the lesson stays where it is.
function openSide() {
  const v = L.lesson;
  if (!S.side) S.tabBefore = S.panelTab;
  S.side = { id: `lesson ${v.id} ${S.lang}`, cheatsheet: v.cheatsheet };
  document.body.classList.add("side-open");
  $("#panel").hidden = false;
  return setPanelTab("cheat");
}

function closeSide() {
  if (!S.side) return;
  S.side = null;
  S.panelTab = S.tabBefore; // the tab that the next exercise opens on
  document.body.classList.remove("side-open");
  if (!S.detail) $("#panel").hidden = true;
}

async function focusCheat() {
  if (S.detail) {
    if (S.panelTab !== "cheat") await setPanelTab("cheat");
  } else if (L.lesson && !$("#view-learn").hidden) {
    if (!S.side) await openSide();
  } else if (location.hash !== "#cheatsheets") {
    location.hash = "#cheatsheets";
    return; // route() builds the view; buildCheat focuses the search box
  }
  const q = S.cheat.host && S.cheat.host.querySelector(".cheat-q");
  if (q) {
    q.focus();
    q.select();
  }
}

async function buildCheat(host, key) {
  const c = S.cheat;
  c.host = host;
  host.dataset.state = "";
  if (S.mock && S.mock.locking) {
    host.innerHTML = cheatLocked();
    return;
  }
  host.innerHTML = `<p class="muted">Loading…</p>`;
  try {
    c.sheets = (await api("GET", "/api/cheatsheets")).sheets; // re-read: edits to cheatsheets/*.md show up
  } catch (e) {
    host.innerHTML = /locked/.test(e.message) ? cheatLocked() : `<p class="muted">${esc(e.message)}</p>`;
    return;
  }
  if (c.host !== host) return;
  if (!c.sheets.length) {
    host.innerHTML = `<p class="muted">No cheat sheets found in <code>cheatsheets/</code>.</p>`;
    return;
  }
  // the sheet of the language in use comes first, then the templates
  const rank = (s) => (s.key === S.lang ? 0 : s.key === "algorithms" ? 1 : 2);
  c.sheets.sort((a, b) => rank(a) - rank(b));
  if (key) c.key = key;
  if (!c.sheets.some((s) => s.key === c.key)) c.key = c.sheets[0].key;
  host.innerHTML = `<div class="cheat-controls">
      <div class="guide-nav cheat-nav">${c.sheets
        .map((s) => `<button class="tab" data-sheet="${esc(s.key)}">${esc(s.title)}<span class="cnt"></span></button>`)
        .join("")}</div>
      <div class="cheat-search">
        <input type="search" class="cheat-q" placeholder="Search all sheets" aria-label="Search the cheat sheets" autocomplete="off" spellcheck="false">
        <select class="cheat-jump" aria-label="Jump to a section"></select>
      </div>
      <div class="cheat-status muted small"></div>
    </div>
    <div class="md cheat-body"></div>
    <p class="muted small cheat-path"></p>`;
  const q = host.querySelector(".cheat-q");
  q.value = c.query;
  q.oninput = () => {
    clearTimeout(c.timer);
    c.timer = setTimeout(() => setCheatQuery(q.value), 150);
  };
  q.onkeydown = (e) => {
    if (e.key === "Escape" && q.value) {
      e.preventDefault();
      e.stopPropagation();
      q.value = "";
      setCheatQuery("");
    }
  };
  host.querySelectorAll("[data-sheet]").forEach(
    (b) =>
      (b.onclick = () => {
        c.key = b.dataset.sheet;
        renderCheat(true);
      }),
  );
  host.dataset.state = "ready";
  await setCheatQuery(c.query, true);
  if (host === $("#cheat-view") || document.activeElement === document.body) q.focus();
}

async function setCheatQuery(text, force = false) {
  const c = S.cheat;
  const query = text.trim();
  if (!force && query === c.query && (c.results !== null) === Boolean(query)) return;
  c.query = query;
  const seq = ++c.seq;
  let results = null;
  if (query) {
    try {
      results = (await api("POST", "/api/cheatsheets/search", { query, lang: S.detail ? S.detail.lang : S.lang })).results;
    } catch (e) {
      if (/locked/.test(e.message) && c.host) c.host.innerHTML = cheatLocked();
      else toast(e.message, "error");
      return;
    }
  }
  if (seq !== c.seq) return; // a newer query has been typed since
  c.results = results;
  renderCheat(true);
}

function renderCheat(toTop) {
  const c = S.cheat;
  const host = c.host;
  if (!host || !c.sheets || host.dataset.state !== "ready") return;
  const chosen = c.sheets.find((s) => s.key === c.key) || c.sheets[0];
  const result = (key) => (c.results ? c.results.find((r) => r.key === key) : null);
  let sheet = chosen; // no hits in the chosen sheet: show the sheet with the most hits instead
  if (c.results && !result(chosen.key).count) {
    const best = c.results.reduce((a, r) => (r.count > a.count ? r : a), { count: 0 });
    if (best.count) sheet = c.sheets.find((s) => s.key === best.key);
  }
  host.querySelectorAll("[data-sheet]").forEach((b) => {
    const r = result(b.dataset.sheet);
    b.classList.toggle("active", b.dataset.sheet === sheet.key);
    b.classList.toggle("nohits", Boolean(r && !r.count));
    b.querySelector(".cnt").textContent = r ? ` ${r.count}` : "";
  });
  host.querySelector(".cheat-q").placeholder = `Search all sheets: ${CHEAT_WORDS[sheet.key] || "sort, heap, window"}…`;
  const status = host.querySelector(".cheat-status");
  const body = host.querySelector(".cheat-body");
  const mine = result(sheet.key);
  if (mine) {
    const others = c.results.filter((r) => r.key !== sheet.key && r.count);
    const also = others.map((r) => `<button class="link" data-go="${esc(r.key)}">${esc(r.title)} (${r.count})</button>`).join(", ");
    const moved = sheet !== chosen ? `Nothing in ${esc(chosen.title)}, showing ${esc(sheet.title)}: ` : "";
    status.innerHTML = mine.count
      ? `${moved}${mine.count} match${mine.count === 1 ? "" : "es"}${moved ? "" : ` in ${esc(sheet.title)}`}${others.length ? ` · also in ${also}` : ""} · <kbd>Esc</kbd> clears`
      : `Nothing matches “${esc(c.query)}” in any sheet. Try fewer or shorter words.`;
    body.innerHTML = mine.count ? cheatMd(mine.markdown) : "";
  } else {
    status.innerHTML = "";
    body.innerHTML = cheatMd(sheet.markdown);
  }
  status.querySelectorAll("[data-go]").forEach(
    (b) =>
      (b.onclick = () => {
        c.key = b.dataset.go;
        renderCheat(true);
      }),
  );
  codeTabs(body);
  colorCode(body);
  if (mine) markWords(body, c.query.split(/\s+/));
  linkify(body);
  const heads = [...body.querySelectorAll("h2")];
  const jump = host.querySelector(".cheat-jump");
  jump.innerHTML = `<option value="">Jump to section…</option>` + heads.map((h, i) => `<option value="${i}">${esc(h.textContent)}</option>`).join("");
  jump.hidden = !heads.length;
  jump.onchange = () => {
    const h = heads[Number(jump.value)];
    if (h) h.scrollIntoView({ block: "start" });
    jump.value = "";
  };
  host.querySelector(".cheat-path").textContent = sheet.path;
  host.dataset.sig = `${c.key}\n${c.query}`;
  if (toTop) {
    let el = host.parentElement; // the nearest scrolling ancestor: the panel, or the view
    while (el && !(el.scrollHeight > el.clientHeight && /auto|scroll/.test(getComputedStyle(el).overflowY))) el = el.parentElement;
    if (el) el.scrollTop = 0;
  }
}

function cheatMd(text) {
  // Plain GitHub Markdown: md() adds line breaks meant for problem statements.
  return window.marked ? window.marked.parse(text || "", { mangle: false, headerIds: false }) : `<pre>${esc(text)}</pre>`;
}

// Wrap every occurrence of the search words in <mark>.
function markWords(root, words) {
  words = words.filter(Boolean);
  if (!words.length) return;
  const re = new RegExp(words.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|"), "gi");
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  for (const node of nodes) {
    const text = node.nodeValue;
    re.lastIndex = 0;
    if (!re.test(text)) continue;
    re.lastIndex = 0;
    const frag = document.createDocumentFragment();
    let last = 0;
    let m;
    while ((m = re.exec(text))) {
      frag.append(text.slice(last, m.index));
      const mark = document.createElement("mark");
      mark.textContent = m[0];
      frag.append(mark);
      last = m.index + m[0].length;
    }
    frag.append(text.slice(last));
    node.replaceWith(frag);
  }
}

// ----------------------------------------------------------------------------- try it (run your function on your own input)

function exampleCall(statement) {
  // the lines that follow the first one of a long call are indented further
  const m = (statement || "").match(/^( +)([A-Za-z_]\w*\((?:.*\n\1 +)*?.*\))\s*(?:->|→)/m);
  return m ? m[2].replace(/\n +/g, "\n  ") : "";
}

// The example of the statement (Python) as somebody types it in the language of the exercise; the server reads both.
function nativeCall(text, lang) {
  if (lang === "python") return text;
  const words = lang === "cpp" ? { "[": "{", "]": "}", True: "true", False: "false", None: "nullptr" } : { "[": "vec![", True: "true", False: "false" };
  // 'abc' is a string; a single letter in quotes stays as it is, since it may be a char
  const quote = (x) => (/^'(?:[^\\]|\\.)'$/.test(x) ? x : `"${x.slice(1, -1).replace(/\\'/g, "'").replace(/"/g, '\\"')}"`);
  return text.replace(/"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|[[\]]|\b(?:True|False|None)\b/g, (x) => (x[0] === "'" ? quote(x) : words[x] || x));
}

function fillTry(text) {
  const input = $("#try-expr");
  input.value = text;
  input.rows = Math.min(8, text.split("\n").length);
}

async function runTry() {
  const d = S.detail;
  const input = $("#try-expr");
  const src = input.value.trim();
  if (!d || S.trying || !src) return;
  S.trying = true;
  $("#btn-try").disabled = true;
  if (S.tryHistory[S.tryHistory.length - 1] !== src) S.tryHistory.push(src);
  S.tryPos = S.tryHistory.length;
  const entry = { src, pending: true };
  S.tryLog.push(entry);
  renderTryLog();
  try {
    if (S.dirty && (await save(true)) === false) {
      Object.assign(entry, { ok: false, error: "Your code could not be saved, so it was not run." });
    } else {
      Object.assign(entry, await api("POST", `/api/exercise/${d.id}/try`, { source: src }));
    }
  } catch (e) {
    Object.assign(entry, { ok: false, error: e.message });
  } finally {
    entry.pending = false;
    S.trying = false;
    $("#btn-try").disabled = false;
    if (S.detail && S.detail.id === d.id) renderTryLog();
  }
}

function renderTryLog() {
  const log = $("#try-log");
  log.innerHTML = S.tryLog
    .map((e) => {
      let h = `<div class="try-entry"><pre class="try-in">&gt;&gt;&gt; ${esc(e.src)}</pre>`;
      if (e.pending) return h + `<div class="muted small">running…</div></div>`;
      if (e.stdout) h += `<pre class="try-out">${esc(e.stdout)}</pre>`;
      if (e.timed_out) h += `<div class="banner bad">Stopped after ${Math.round(e.timeout_s)} s. Is there an infinite loop?</div>`;
      else if (e.compile_error) h += `<div class="banner bad">Your code does not compile yet:</div><pre class="try-err">${esc(e.compile_error)}</pre>`;
      else if (e.ok === false) h += `<pre class="try-err">${esc(e.error)}</pre>`;
      else if (e.value !== null && e.value !== undefined) h += `<pre class="try-val">${esc(e.value)}</pre>`;
      else if (!e.stdout) h += `<div class="muted small">(ran; nothing returned or printed)</div>`;
      return h + `</div>`;
    })
    .join("");
  linkPlaces(log);
  log.scrollTop = log.scrollHeight;
}

function initTry() {
  const input = $("#try-expr");
  $("#btn-try").onclick = runTry;
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      runTry();
    } else if ((e.key === "ArrowUp" || e.key === "ArrowDown") && !input.value.includes("\n") && S.tryHistory.length) {
      e.preventDefault();
      S.tryPos = Math.max(0, Math.min(S.tryHistory.length, S.tryPos + (e.key === "ArrowUp" ? -1 : 1)));
      input.value = S.tryHistory[S.tryPos] ?? "";
    }
  });
}

// ----------------------------------------------------------------------------- tests, compare, reset

async function runTests() {
  const d = S.detail;
  if (!d || S.busy) return;
  S.busy = true;
  updateButtons();
  setBottomTab("results");
  $("#results").innerHTML = `<div class="running">Running tests…</div>`;
  try {
    if (S.dirty && (await save(true)) === false) {
      $("#results").innerHTML = "";
      return;
    }
    const r = await api("POST", `/api/exercise/${d.id}/test`);
    if (!S.detail || S.detail.id !== d.id) return;
    renderResults(r);
    linkPlaces($("#results"));
    markErrors(r);
    if (r.record && !r.record.already) {
      await refreshDetail();
      await refreshList();
      if (S.mock) await refreshMock();
    }
  } catch (e) {
    $("#results").innerHTML = `<div class="banner bad">${esc(e.message)}</div>`;
  } finally {
    S.busy = false;
    updateButtons();
  }
}

function renderResults(r) {
  const box = $("#results");
  if (r.untouched) {
    box.innerHTML = `<div class="banner info">This is still the empty stub. Write your solution in the editor first; there is nothing to test yet.</div>`;
    return;
  }
  if (r.compile_error) {
    box.innerHTML = `<div class="banner bad">${S.detail.lang === "python" ? "<b>Python cannot read your file yet</b>, so no test ran." : "<b>Your code does not compile yet</b>, so no test ran. Start with the first message: later ones are often its consequences."}</div><pre class="compile">${esc(r.compile_error)}</pre>`;
    return;
  }
  if (r.timed_out) {
    box.innerHTML = `<div class="banner bad">The tests were stopped after ${Math.round(r.timeout_s)} s. The usual cause is an infinite loop: a <code>while</code> loop whose condition never changes, or a recursion without a base case.</div>`;
    return;
  }
  if (!r.cases.length) {
    box.innerHTML = `<div class="banner bad"><b>The tests could not run.</b> Usually a syntax error or an exception while importing your file. pytest says:</div><pre>${esc(r.output)}</pre>`;
    return;
  }
  let html = "";
  if (r.ok) {
    html += `<div class="banner ok"><b>✓ All ${r.passed} tests passed</b> <span class="small">(${r.seconds} s)</span>`;
    if (r.record && r.record.already && S.detail && S.detail.lesson) {
      html += `<div class="next">Still passing. <a class="button primary" href="#learn/${esc(S.detail.lesson.id)}">Back to the lesson</a></div>`;
    } else if (r.record && r.record.already) {
      html += `<div class="next">Still passing (this pass was already recorded). For a timed redo, use Reset.</div>`;
    } else if (r.record && S.detail && S.detail.lesson) {
      const used = [r.record.hints ? `${r.record.hints} hint(s)` : "", r.record.solution_seen ? "a look at the solution" : ""].filter(Boolean).join(" and ");
      html += `<div class="next">Recorded${used ? `, using ${esc(used)}` : ""}. Compare your code with the reference, then go on with the lesson. <button class="link" id="res-sol">Compare</button></div>`;
      html += `<div class="next"><a class="button primary" href="#learn/${esc(S.detail.lesson.id)}">Back to the lesson</a></div>`;
    } else if (r.record) {
      const rec = r.record;
      const t = rec.mock ? (rec.late ? " after the mock deadline" : " within the mock deadline") : rec.seconds !== null ? ` in ${fmt(rec.seconds)} (${rec.first_pass_minutes ? `first-pass target ${rec.first_pass_minutes}:00, redos ${rec.target_minutes}:00` : `target ${rec.target_minutes}:00`})` : "";
      const used = [rec.hints ? `${rec.hints} hint(s)` : "", rec.solution_seen ? "a look at the solution" : ""].filter(Boolean).join(" and ");
      html += `<div class="next">Recorded${esc(t)}${used ? `, using ${esc(used)}: it will come back soon for a clean run` : ""}. Next redo: <b>${fmtDate(rec.due)}</b>.</div>`;
      html += `<div class="next">Now compare your code with the reference and read its Notes. <button class="link" id="res-sol">Compare</button></div>`;
      if (!rec.mock) {
        html += `<div class="next">${takeawayForm(S.detail.base_id, rec.takeaway, rec.takeaway ? "Last time you wrote this about the trick. Still true?" : "The trick, in one line of your own:")}</div>`;
        html += nextLanguages(S.detail);
      }
    }
    html += `</div>`;
  } else {
    html += `<div class="banner bad"><b>${r.failed} of ${r.cases.length} tests failed.</b> Read the first failure: which input, what was expected, what you returned. Reproduce it in <b>Try it</b> to experiment.</div>`;
  }
  if (r.steps && r.steps.length) html += `<div class="lab-run"><b>Lab steps</b>${labStepsHtml(r.steps)}</div>`;
  const order = { fail: 0, skip: 1, pass: 2 };
  const cases = [...r.cases].sort((a, b) => order[a.outcome] - order[b.outcome]);
  html += `<ul class="cases">${cases
    .map((c) => {
      const mark = c.outcome === "pass" ? "✓" : c.outcome === "fail" ? "✗" : "–";
      let body = "";
      if (c.outcome === "fail") {
        body = `${failedCall(c)}<pre>${esc(c.message || "(no message)")}</pre>`;
        if (c.details) body += `<details class="more"><summary>full traceback</summary><pre>${esc(c.details)}</pre></details>`;
      }
      return `<li class="case ${c.outcome}"><span class="mark">${mark}</span> <span class="name">${esc(niceTest(c.name))}</span>${body}</li>`;
    })
    .join("")}</ul>`;
  html += `<details class="more"><summary>pytest output</summary><pre>${esc(r.output)}</pre></details>`;
  box.innerHTML = html;
  const b = $("#res-sol");
  if (b) b.onclick = showSolution;
  wireTakeaways(box);
  wireNextLanguages(box);
  const shown = cases.filter((c) => c.outcome === "fail" && c.call && c.call.tryable);
  box.querySelectorAll(".to-try").forEach((btn, i) => {
    btn.onclick = () => {
      fillTry(nativeCall(shown[i].call.code, S.detail.lang));
      setBottomTab("try");
    };
  });
}

// The call that made a test fail and what came back (gymlib/failing.py).
function failedCall(c) {
  const x = c.call;
  if (!x) return "";
  const lang = S.detail ? S.detail.lang : "python";
  const colour = (code) => (window.CodeMirror ? codeHtml(code, lang) : esc(code));
  const row = (label, html) => `<span class="fc-label">${label}</span><code class="hl">${html}</code>`;
  let rows = row("Call", colour(nativeCall(x.code, lang)));
  if (x.raised) rows += row("Stopped with", esc(x.raised));
  else if (x.changed) rows += row("Left behind", colour(nativeCall(x.changed, lang)));
  else rows += row("Returned", colour(nativeCall(x.returned, lang)));
  return `<div class="failed-call">${rows}</div>
    ${x.tripped ? `<p class="small">The test could not go on with what came back (${esc(x.tripped)}). Look at the type and the shape of your result first.</p>` : ""}
    ${x.tryable ? `<button class="to-try">Open this call in Try it</button>` : ""}`;
}

async function showSolution() {
  const d = S.detail;
  if (d.locked) {
    toast("The reference solution is locked during the mock interview.", "error");
    return;
  }
  const passed = d.status === "solved" || d.status === "due";
  if (!passed) {
    const ok = await confirmDlg(
      "Show the reference solution?",
      `<p>You learn more from ten more minutes of struggle, a look at the <b>Pattern guide</b>, or a hint.</p>
       <p class="muted">If you look now, your next pass counts as "peeked" and the exercise comes back for a redo in 2 days.</p>`,
      "Show solution",
    );
    if (!ok) return;
  }
  try {
    const r = await api("POST", `/api/exercise/${d.id}/solution`);
    $("#solution-title").textContent = `${passed ? "Compare" : "Reference solution"} · ${baseId(d.id)} · ${d.title}`;
    const mine = $("#cmp-mine");
    const ref = $("#cmp-ref");
    mine.innerHTML = "";
    ref.innerHTML = "";
    const views = [];
    if (window.CodeMirror) {
      const opts = { mode: LANGS[d.lang].mode, readOnly: true, lineNumbers: true, theme: S.editor ? S.editor.getOption("theme") : "default" };
      views.push(CodeMirror(mine, { ...opts, value: getCode() }), CodeMirror(ref, { ...opts, value: r.reference }));
    } else {
      mine.innerHTML = `<pre>${esc(getCode())}</pre>`;
      ref.innerHTML = `<pre>${esc(r.reference)}</pre>`;
    }
    $("#cmp-notes").innerHTML = r.notes ? md(r.notes) : `<p class="muted">This solution has no Notes.</p>`;
    enhance($("#cmp-notes"), d.lang);
    $("#solution").showModal();
    views.forEach((cm) => {
      cm.refresh();
      foldDocstring(cm);
    });
  } catch (e) {
    toast(e.message, "error");
  }
}

async function resetExercise() {
  const d = S.detail;
  const ok = await confirmDlg(
    `Reset ${baseId(d.id)}?`,
    `<p>The editor gets a fresh stub so you can redo the exercise from scratch.</p>
     <p class="muted">Your current attempt is backed up in <code>.gym/attempts/${esc(d.id)}/</code>. Your Steps notes are kept.</p>`,
    "Reset",
  );
  if (!ok) return;
  try {
    if (S.dirty) await save(true);
    const r = await api("POST", `/api/exercise/${d.id}/reset`);
    if (r.backup) toast(`Previous attempt backed up to ${r.backup}`);
    S.dirty = false;
    await openExercise(d.id);
    await refreshList();
  } catch (e) {
    toast(e.message, "error");
  }
}

// ----------------------------------------------------------------------------- exercise view

async function openExercise(id) {
  if (S.detail && S.dirty) await save(true);
  let d;
  try {
    d = await api("GET", `/api/exercise/${encodeURIComponent(id)}`);
  } catch (e) {
    toast(e.message, "error");
    return;
  }
  closeDialogs();
  hideViews(); // first: it notes where the learner was in an open lesson
  closeSide();
  // your own answer is there to be looked at on purpose: another problem opens on its statement
  if (S.panelTab === "mine" && !(S.detail && S.detail.base_id === d.base_id)) S.panelTab = "problem";
  S.detail = d;
  setSideMode(d.lesson ? "lessons" : "exercises");
  S.hash = d.hash;
  S.dirty = false;
  S.guideFor = null;
  S.tryLog = [];
  $("#workspace").hidden = false;
  $("#panel").hidden = false;
  if (S.editor) S.editor.setOption("mode", LANGS[d.lang].mode);
  setCode(d.code);
  if (S.editor) {
    S.editor.refresh();
    S.editor.focus();
  }
  renderHeader();
  $("#statement").innerHTML = md(d.statement);
  enhance($("#statement"));
  $("#given-link").hidden = d.lang === "python";
  $("#given-link").innerHTML = d.lang === "python" ? "" : `${d.lang === "cpp" ? "Headers and types" : "Types and imports"}: ${givenLink(d.lang)}`;
  renderHints();
  renderSteps();
  renderMineTab();
  setPanelTab(S.panelTab);
  $("#results").innerHTML = d.debugging
    ? `<div class="banner info">Debugging exercise: this code runs but contains planted bugs. Run the tests first to see the symptoms, then find and fix the bugs.</div>`
    : "";
  fillTry(nativeCall(exampleCall(d.statement), d.lang));
  $("#try-lang").textContent = d.lang === "python" ? "" : ` · write the call as in ${LANGS[d.lang].name} or as in Python`;
  renderTryLog();
  setBottomTab(S.bottomTab);
  setElapsed(d.elapsed);
  updateButtons();
  renderTree();
  document.title = `${baseId(d.id)} · ${d.title} — Training Gym`;
}

async function refreshDetail() {
  // After a pass: update status, clock and hints without touching the editor or the notes being edited.
  const d = await api("GET", `/api/exercise/${S.detail.id}`);
  const { code, hash, notes, ...rest } = d;
  Object.assign(S.detail, rest);
  if (!S.dirty) S.hash = hash;
  renderHeader();
  renderHints();
  renderMineTab();
  setElapsed(d.elapsed);
}

function renderHeader() {
  const d = S.detail;
  $("#ex-id").textContent = baseId(d.id);
  renderVersions();
  renderLanguages();
  $("#ex-title").textContent = d.title;
  $("#ex-title").title = d.title;
  const badge = $("#ex-diff");
  badge.textContent = d.difficulty;
  badge.className = "badge " + d.difficulty;
  const dot = $("#ex-status");
  dot.className = "status-dot s-" + d.status;
  dot.title = STATUS_TEXT[d.status] || d.status;
  const meta = [d.track_name];
  if (d.passes) meta.push(`solved ×${d.passes}`);
  if (d.due) meta.push(`next redo ${fmtDate(d.due)}`);
  $("#ex-meta").textContent = meta.join(" · ");
  $("#ex-meta").title = meta.join(" · ");
  const links = $("#lesson-links");
  if (d.lesson) {
    links.innerHTML = `<a class="button" href="#learn/${esc(d.lesson.id)}">← Back to the lesson</a> <span class="muted small">Part of <b>${esc(d.lesson.title)}</b> · ${d.lesson.role === "complete" ? "fill in the lines marked TODO" : d.lesson.role === "build" ? "build it step by step, testing as you go" : "write it yourself"} · no clock</span>`;
  } else if (d.lessons && d.lessons.length && !d.locked) {
    links.innerHTML = `<span class="muted small">New to this pattern? Lesson: ${d.lessons
      .map((x) => `<a href="#learn/${esc(x.id)}">${esc(x.title)}</a>${x.status === "done" || x.status === "tested_out" ? " ✓" : ""}`)
      .join(", ")}</span>`;
  }
  links.hidden = !(d.lesson || (d.lessons && d.lessons.length && !d.locked));
  const sol = $("#btn-solution");
  sol.disabled = Boolean(d.locked);
  sol.textContent = d.locked ? "🔒 Locked during the mock round" : d.status === "solved" || d.status === "due" ? "Compare with the reference" : "Show solution";
}

// The languages of the open exercise. Each version has its own file, passes and redos.
function renderVersions() {
  const d = S.detail;
  const box = $("#ex-langs");
  box.hidden = !d.languages.length || Boolean(d.locked); // a mock round is held in one language
  box.innerHTML = d.languages
    .map((v) => `<button data-lang="${v.key}" aria-pressed="${v.key === d.lang}" title="${esc(v.name)}: ${STATUS_TEXT[v.status] || v.status}">${esc(v.name)}${v.status === "solved" || v.status === "due" ? " ✓" : ""}</button>`)
    .join("");
  box.querySelectorAll("button").forEach((b) => (b.onclick = () => setLanguage(b.dataset.lang)));
}

// Work in another language from now on. An open exercise is reopened in it, if it exists there.
async function setLanguage(key) {
  const open = S.detail && S.detail.languages.find((v) => v.key === key);
  try {
    if (S.dirty) await save(true);
    if (key !== S.lang) await api("POST", "/api/language", { lang: key });
  } catch (e) {
    toast(e.message, "error"); // no compiler, for example
    renderLanguages();
    return;
  }
  L.course = null; // its lessons depend on the language (learn.js)
  await refreshList();
  if (open && open.id !== S.detail.id) location.hash = `#${open.id}`;
  else if (!S.detail) await route(); // Today, Progress, a lesson...: show it for the new language
}

// The switch in the top bar shows what you are looking at: the language of the open exercise, else the one in use.
function renderLanguages() {
  const pick = $("#lang");
  const d = S.detail;
  if (!S.list) return;
  const only = d && !d.languages.length; // NumPy, PyTorch...: there is nothing to choose
  const now = d ? d.lang : S.lang;
  const all = d && !only ? d.languages : S.list.language.all;
  pick.disabled = Boolean(only || (d && d.locked));
  pick.innerHTML = only
    ? `<option>${esc(LANGS[now].name)} only</option>`
    : all.map((x) => `<option value="${x.key}"${x.key === now ? " selected" : ""}>${esc(x.name)}</option>`).join("");
  pick.parentElement.title = only
    ? "This exercise exists in Python only. Data structures and algorithms also come in C++ and Rust."
    : d && d.locked
      ? "A mock round is held in one language."
      : "Data structures and algorithms in Python, C++ or Rust. Everything else stays in Python.";
}

function updateButtons() {
  const has = !!S.detail;
  const run = $("#btn-run");
  run.disabled = !has || S.busy;
  run.textContent = S.busy ? "Running…" : "Run tests";
  const sv = $("#btn-save");
  sv.disabled = !has || !S.dirty;
  sv.textContent = S.dirty ? "Save •" : "Saved";
}

// ----------------------------------------------------------------------------- sidebar and welcome

async function refreshList() {
  try {
    S.list = await api("GET", "/api/exercises");
  } catch (e) {
    toast(e.message, "error");
    return;
  }
  const ex = S.list.exercises;
  S.ids = new Map(ex.map((e) => [e.base_id, e.id]));
  S.lang = S.list.language.active;
  renderLanguages();
  const solved = ex.filter((e) => e.passes > 0).length;
  const due = ex.filter((e) => e.status === "due").length;
  $("#overall").textContent = `${solved}/${ex.length} solved${due ? ` · ${due} due for a redo` : ""}`;
  renderTree();
}

const plainWords = (text) => (text || "").toLowerCase().replace(/[_\s-]+/g, " ").trim();

// Each of the two lists has its own filter.
function setSideMode(mode) {
  if (mode === S.sideMode) return;
  S.filters[S.sideMode] = $("#filter").value;
  S.sideMode = mode;
  $("#filter").value = S.filters[mode];
}

function renderTree() {
  if (!S.list) return;
  const lessons = S.sideMode === "lessons";
  document.querySelectorAll("#side-mode button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.mode === S.sideMode)));
  $("#filter-more").hidden = lessons;
  $("#filter").placeholder = lessons ? "Filter: hashing, softmax…" : "Filter: alg, numpy, two pointers…";
  $("#filter").setAttribute("aria-label", lessons ? "Filter lessons" : "Filter exercises");
  $("#tree").setAttribute("aria-label", lessons ? "Lessons" : "Exercises");
  if (lessons) return renderLessonTree(); // learn.js
  const words = plainWords($("#filter").value).split(" ").filter(Boolean);
  const status = $("#filter-status").value;
  const diff = $("#filter-diff").value;
  const q = words.length || status || diff;
  const fits = (e, track) =>
    (!status || (status === "new" ? e.status === "new" || e.status === "missing" : e.status === status)) &&
    (!diff || e.difficulty === diff) &&
    words.every((w) => plainWords(`${e.base_id} ${e.title} ${track} ${e.group}`).includes(w));
  const cur = S.detail && S.detail.base_id;
  let html = "";
  for (const t of S.list.tracks) {
    const items = S.list.exercises.filter((e) => e.track === t.id);
    const shown = q ? items.filter((e) => fits(e, t.name)) : items;
    if (!shown.length) continue;
    const solved = items.filter((e) => e.passes > 0).length;
    const open = q || S.openTracks.has(t.id) || shown.some((e) => e.base_id === cur);
    html += `<details data-track="${t.id}"${open ? " open" : ""}><summary>${esc(t.name)}<span class="count">${solved}/${items.length}</span></summary>`;
    let group = null;
    for (const e of shown) {
      if (e.group && e.group !== group) {
        group = e.group;
        html += `<div class="group-label">${esc(niceGroup(group))}</div>`;
      }
      html += `<a class="item s-${e.status}${e.base_id === cur ? " active" : ""}" href="#${e.id}" title="${esc(e.title)} · ${e.difficulty} · ${e.minutes} min · ${STATUS_TEXT[e.status] || e.status}">
        <span class="icon">${ICON[e.status] || "·"}</span><span class="id">${e.base_id}</span><span class="t">${esc(e.title)}</span></a>`;
    }
    html += `</details>`;
  }
  const nav = $("#tree");
  nav.innerHTML = html || `<p class="muted small" style="padding: 8px">No match.</p>`;
  nav.querySelectorAll("details").forEach((el) =>
    el.addEventListener("toggle", () => {
      if (q) return;
      if (el.open) S.openTracks.add(el.dataset.track);
      else S.openTracks.delete(el.dataset.track);
    }),
  );
  const active = nav.querySelector(".item.active");
  if (active) active.scrollIntoView({ block: "nearest" });
}

// ----------------------------------------------------------------------------- views: today, progress, mock, flashcards

const VIEWS = ["today", "learn", "progress", "mock", "quiz", "cheatsheets"];
const TITLES = { today: "Today", learn: "Learn", progress: "Progress", mock: "Mock interview", quiz: "Flashcards", cheatsheets: "Cheat sheets" };

function hideViews() {
  rememberPlace(); // learn.js
  VIEWS.forEach((v) => ($(`#view-${v}`).hidden = true));
  document.querySelectorAll(".topnav a").forEach((a) => a.classList.remove("active"));
}

function showView(name) {
  closeDialogs();
  hideViews();
  closeSide();
  S.detail = null;
  if (name === "learn") setSideMode("lessons");
  renderLanguages();
  $(`#view-${name}`).hidden = false;
  $("#workspace").hidden = true;
  $("#panel").hidden = true;
  document.querySelectorAll(".topnav a").forEach((a) => a.classList.toggle("active", a.dataset.view === name));
  document.title = `${TITLES[name]} — Training Gym`;
  renderTree();
}

const bar = (done, total, cls = "") =>
  `<div class="bar ${cls}" title="${done}/${total}"><span style="width:${total ? Math.round((100 * done) / total) : 0}%"></span></div>`;
const exLink = (x) => `<a href="#${esc(x.id)}">${idHtml(x.id)} · ${esc(x.title)}</a>`;
const fmtHM = (sec) => {
  const h = Math.floor(sec / 3600);
  const m = Math.round((sec % 3600) / 60);
  return h ? `${h} h ${m} min` : `${m} min`;
};
const todo = (x, extra = "") =>
  `<li class="todo${x.done ? " done" : ""}"><span class="check">${x.done ? "✓" : "○"}</span>${exLink(x)} <span class="muted small">${extra}</span></li>`;

async function showToday() {
  showView("today");
  const box = $("#today");
  let t;
  try {
    t = await api("GET", "/api/today");
  } catch (e) {
    box.innerHTML = `<div class="banner bad">${esc(e.message)}</div>`;
    return;
  }
  const count = (xs) => `${xs.filter((x) => x.done).length}/${xs.length}`;
  const when = new Date(`${t.date}T00:00`).toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long" });
  const cards = Math.min(t.cards.done, t.cards.target);
  let html = `<h1>Today · ${esc(when)}</h1>`;
  if (t.mock) html += `<div class="banner warn">A mock round is running. <a href="#mock">Go to the round</a></div>`;
  html += `<p class="muted">Your daily session from PLAN.md, about 90 minutes. Items tick off as you complete them.</p>`;
  const ln = t.learn;
  if (ln && ln.total && !t.mock && (ln.next || ln.reviews_due)) {
    const rows = [];
    if (ln.reviews_due) rows.push(`<li class="todo"><span class="check">↻</span><a href="#learn/review"><b>Review ${ln.reviews_due} lesson${ln.reviews_due === 1 ? "" : "s"}</b></a> <span class="muted small">a few questions each</span></li>`);
    if (ln.patterns && ln.patterns.suggest) rows.push(`<li class="todo"><span class="check">◇</span><a href="#learn/patterns"><b>Mixed practice: which technique fits?</b></a> <span class="muted small">${ln.patterns.new + ln.patterns.missed} problems waiting · about 5 min</span></li>`);
    if (ln.next) rows.push(`<li class="todo"><span class="check">→</span><a href="#learn/${esc(ln.next.id)}"><b>${ln.next.status === "new" ? "Lesson" : "Continue"}: ${esc(ln.next.title)}</b></a> <span class="muted small">${ln.next.minutes} min</span></li>`);
    if (ln.planner && ln.planner.set && !ln.planner.finished) {
      const state = ln.planner.fits ? "on track" : `needs ${ln.planner.needed_hours} h a week to finish in time`;
      rows.push(`<li class="todo"><span class="check">▦</span><a href="#learn/plan"><b>Your plan: week ${ln.planner.week} of ${ln.planner.weeks}</b></a> <span class="muted small">${plural(ln.planner.this_week.length, "lesson")} planned for this week · ${state}</span></li>`);
    }
    html += `<section class="card"><h2>Learn <span class="muted small">${ln.done}/${ln.total} lessons</span></h2><ul class="todos">${rows.join("")}</ul>
      <p class="muted small">New to a pattern? Take its lesson first, then meet it in the gym. <a href="#learn">Course map</a></p></section>`;
  }
  html += `<section class="card"><h2>1 · Warm-up: redos due <span class="muted small">${count(t.redos)}</span></h2>`;
  html += t.redos.length
    ? `<ul class="todos">${t.redos.map((r) => todo(r, `${r.minutes} min · ${esc(r.reason)}`)).join("")}</ul>
       <p class="muted small">Redo from a fresh stub (Reset), without hints, within the target time. One is enough for the warm-up.</p>`
    : `<p class="muted">Nothing is due. Warm up with five flashcards instead.</p>`;
  html += (t.other_redos || [])
    .map((x) => `<p class="muted small">${plural(x.n, "redo")} waiting in ${esc(x.name)}. <button class="link" data-lang="${x.lang}">Switch to ${esc(x.name)}</button></p>`)
    .join("");
  html += `</section>`;
  html += `<section class="card"><h2>2 · Algorithms <span class="muted small">${count(t.algo)}</span></h2><ul class="todos">${t.algo.map((x) => todo(x, `${x.difficulty} · ${x.minutes} min`)).join("")}</ul></section>`;
  html += `<section class="card"><h2>3 · ML coding <span class="muted small">${count(t.ml)}</span></h2><ul class="todos">${t.ml.map((x) => todo(x, `${x.difficulty} · ${x.minutes} min`)).join("")}</ul></section>`;
  html += `<section class="card"><h2>4 · Flashcards <span class="muted small">${cards}/${t.cards.target}</span></h2>${bar(cards, t.cards.target)}<p><a class="button primary" href="#quiz">Start flashcards</a></p></section>`;
  const closed = t.close.filter((x) => x.takeaway).length;
  html += `<section class="card"><h2>5 · Close${t.close.length ? ` <span class="muted small">${closed}/${t.close.length}</span>` : ""}</h2><p class="muted">For each exercise you passed today, press <b>Compare with the reference</b>, read the Notes, and write one line in your own words about the trick. It comes back after your next pass.</p>${t.close
    .map((x) => takeawayForm(x.id, x.takeaway, exLink(x)))
    .join("")}</section>`;
  box.innerHTML = html;
  wireTakeaways(box);
  box.querySelectorAll("button[data-lang]").forEach((b) => (b.onclick = () => setLanguage(b.dataset.lang)));
}

// Patterns down, languages across: solved, and how the last pass of each went.
function patternTable(p) {
  const cell = (c, total) => {
    if (!c.solved) return `<td class="pt-none"><span class="muted">0/${total}</span></td>`;
    const notes = [
      c.clean < c.solved ? `${c.clean} clean` : "all clean",
      c.hints ? plural(c.hints, "hint") : "",
      c.peeks ? `${plural(c.peeks, "look")} at the solution` : "",
      c.ratio !== null ? `${c.ratio.toFixed(1)}× the target` : "",
    ].filter(Boolean);
    return `<td>${bar(c.solved, total, c.clean < c.solved ? "slow" : "good")}<b>${c.solved}/${total}</b> <span class="muted small">${notes.join(" · ")}</span></td>`;
  };
  return `<section class="card"><h2>Algorithm patterns</h2><p class="muted small">For each language: solved problems, and how their last passes went. Clean means no hint, no look at the solution, and in time.</p>
    <div class="pt-scroll"><table class="patterns"><thead><tr><th>Pattern</th>${p.languages.map((x) => `<th>${esc(x.name)}</th>`).join("")}</tr></thead><tbody>${p.by_language
      .map((g) => `<tr><th scope="row">${esc(g.name)}</th>${p.languages.map((x) => cell(g.langs[x.key], g.total)).join("")}</tr>`)
      .join("")}</tbody></table></div></section>`;
}

async function showProgress() {
  showView("progress");
  const box = $("#progress");
  let p;
  try {
    p = await api("GET", "/api/progress");
  } catch (e) {
    box.innerHTML = `<div class="banner bad">${esc(e.message)}</div>`;
    return;
  }
  const tiles = [
    ["Solved", `${p.solved}/${p.total}`],
    ["Due for a redo", p.due],
    ["Streak", `${p.streak} day${p.streak === 1 ? "" : "s"}`],
    ["Passes, last 7 days", p.week],
    ["Practice time logged", fmtHM(p.practice_seconds)],
    ["Mock rounds", p.mocks.length],
  ];
  if (p.lessons && p.lessons.total) tiles.splice(1, 0, ["Lessons done", `${p.lessons.done}/${p.lessons.total}`]);
  const rows = (items, cells) => `<table class="bars">${items.map((x) => `<tr>${cells(x)}</tr>`).join("")}</table>`;
  const lang = p.language && p.language.active !== "python" ? ` in ${esc(p.language.name)}` : "";
  let html = `<h1>Progress</h1>${lang ? `<p class="muted">Solved and due exercises on algorithms are counted${lang}; streak, activity and speed in every language.</p>` : ""}<div class="tiles">${tiles.map(([k, v]) => `<div class="tile"><div class="tile-v">${esc(v)}</div><div class="muted small">${esc(k)}</div></div>`).join("")}</div>`;
  if (p.weakest.length) {
    html += `<section class="card"><h2>Least sure</h2><p class="muted small">Patterns whose last passes most often needed a hint, a look at the solution or too much time. Read the lesson again, then redo one problem.</p><ul class="todos">${p.weakest
      .map((g) => `<li class="todo"><span class="check">↻</span><b>${esc(g.name)}</b> <span class="muted small">${Math.round(100 * g.unsure)}% of its solved problems were not clean${g.lesson ? ` · lesson: <a href="#learn/${esc(g.lesson.id)}">${esc(g.lesson.title)}</a>` : ""}</span></li>`)
      .join("")}</ul></section>`;
  }
  html += `<section class="card"><h2>Tracks</h2>${rows(p.tracks, (t) => `<td>${esc(t.name)}</td><td class="w">${bar(t.solved, t.total)}</td><td class="num">${t.solved}/${t.total}</td><td class="num">${t.due ? `<span class="due">↻ ${t.due}</span>` : ""}</td>`)}</section>`;
  html += patternTable(p);
  if (p.modules.length) {
    html += `<section class="card"><h2>Lessons by module</h2>${rows(p.modules, (m) => `<td>${m.next ? `<a href="#learn/${esc(m.next)}">${esc(m.title)}</a>` : esc(m.title)}${m.optional ? ` <span class="muted small">optional</span>` : ""}</td><td class="w">${bar(m.done, m.total)}</td><td class="num">${m.done}/${m.total}</td><td></td>`)}</section>`;
  }
  const maxA = Math.max(1, ...p.activity.map((a) => a.passes));
  html += `<section class="card"><h2>Activity, last 4 weeks</h2><div class="activity">${p.activity
    .map((a) => `<div class="col" title="${a.date}: ${a.passes} pass(es)"><span style="height:${Math.round((100 * a.passes) / maxA)}%"></span></div>`)
    .join("")}</div><p class="muted small">One bar per day; height = exercises passed.</p></section>`;
  const maxS = Math.max(1.5, ...p.speed.map((x) => x.ratio || 0));
  html += `<section class="card"><h2>Do redos get faster?</h2><p class="muted small">Average time as a fraction of the target, by attempt number. Below 1.0× is within the target.</p>${rows(
    p.speed,
    (x) =>
      `<td>${esc(x.label)}</td><td class="w">${
        x.ratio === null
          ? `<span class="muted small">no timed passes yet</span>`
          : `<div class="bar ${x.ratio <= 1 ? "good" : "slow"}"><span style="width:${Math.round((100 * x.ratio) / maxS)}%"></span></div>`
      }</td><td class="num">${x.ratio === null ? "" : `${x.ratio.toFixed(2)}×`}</td><td class="num muted small">${x.n ? `n=${x.n}` : ""}</td>`,
  )}</section>`;
  html += `<section class="card"><h2>Flashcards</h2>${rows(p.quiz, (b) => `<td>${esc(b.title)}</td><td class="w">${bar(b.right, b.count)}</td><td class="num">${b.right}/${b.count}</td><td class="num muted small">seen ${b.seen}</td>`)}<p class="muted small">Bar = cards whose last answer was right.</p></section>`;
  if (p.mocks.length) {
    html += `<section class="card"><h2>Recent mock rounds</h2><ul class="todos">${p.mocks
      .map((m) => `<li>${fmtDate(m.started)} · ${esc(m.track)} · ${m.items.filter((i) => i.passed && !i.late).length}/${m.items.length} solved in time${m.abandoned ? " · abandoned" : ""}</li>`)
      .join("")}</ul></section>`;
  }
  box.innerHTML = html;
}

// ---- mock rounds

async function refreshMock() {
  try {
    S.mock = (await api("GET", "/api/mock")).mock;
  } catch (_) {
    /* keep the last known state */
  }
  updateMockBanner();
}

const mockLeft = (m) => Math.max(0, Math.round((new Date(m.deadline) - Date.now()) / 1000));

function updateMockBanner() {
  const b = $("#mock-banner");
  const m = S.mock;
  if (!m) {
    b.hidden = true;
    return;
  }
  const left = mockLeft(m);
  const passed = m.items.filter((i) => i.passed).length;
  b.hidden = false;
  b.className = "mock-banner" + (left === 0 ? " over" : left < 300 ? " late" : "");
  b.textContent = `Mock · ${left ? `${fmt(left)} left` : "time is up"} · ${passed}/${m.items.length} passed`;
  const clock = $("#mk-clock");
  if (clock && !$("#view-mock").hidden) {
    clock.textContent = left ? `${fmt(left)} left` : "Time is up. Finish the round to see your summary.";
    clock.className = "mk-clock" + (left === 0 ? " over" : left < 300 ? " late" : "");
  }
}

async function showMock() {
  showView("mock");
  await refreshMock();
  if (S.mock) renderMockRound();
  else renderMockSetup();
}

function renderMockSetup(summary) {
  const tracks = S.list ? S.list.tracks : [];
  $("#mock").innerHTML = `${summary ? renderMockSummary(summary) : ""}
    <h1>Mock interview</h1>
    <p>Practise under interview conditions: random problems, fresh stubs and one shared countdown. <b>Hints, the reference solution, the pattern guide, the cheat sheets and the lessons are locked</b> until you finish the round; <b>Try it</b> and <b>Run tests</b> stay available, as in most real interviews.</p>
    <section class="card form">
      <label>Track <select id="mk-track"><option value="">Any track</option>${tracks
        .map((t) => `<option value="${t.id}"${t.id === "01_algorithms" ? " selected" : ""}>${esc(t.name)}</option>`)
        .join("")}</select></label>
      <label>Language <select id="mk-lang">${S.list.language.all.map((x) => `<option value="${x.key}"${x.key === S.lang ? " selected" : ""}>${esc(x.name)}</option>`).join("")}</select></label>
      <label>Difficulty <select id="mk-diff"><option value="any">Any</option><option value="easy">Easy</option><option value="medium" selected>Medium</option><option value="hard">Hard</option></select></label>
      <label>Problems <select id="mk-n"><option>1</option><option selected>2</option><option>3</option></select></label>
      <label>Minutes <input id="mk-min" type="number" min="5" max="240" placeholder="sum of targets"></label>
      <button id="mk-start" class="primary">Start the round</button>
    </section>
    <p class="muted small">A classic FAANG-style coding round is two medium algorithm problems in about 40–45 minutes. Say your approach out loud before you type.</p>`;
  $("#mk-start").onclick = startMock;
  const track = $("#mk-track");
  const lang = $("#mk-lang");
  track.onchange = () => {
    const t = tracks.find((x) => x.id === track.value);
    const only = Boolean(t && !t.languages);
    lang.disabled = only;
    lang.value = only ? "python" : S.lang;
    lang.title = only ? `${t.name} exists in Python only` : "";
  };
  track.onchange();
}

async function startMock() {
  const body = {
    track: $("#mk-track").value,
    lang: $("#mk-lang").disabled ? null : $("#mk-lang").value, // for data structures and algorithms; other tracks are in Python
    difficulty: $("#mk-diff").value,
    n: Number($("#mk-n").value),
    minutes: Number($("#mk-min").value) || null,
  };
  const ok = await confirmDlg(
    "Start the mock round?",
    `<p>The problems get fresh stubs (previous attempts are backed up in <code>.gym/attempts/</code>).</p>
     <p>Hints, the reference solution, the pattern guide, the cheat sheets and the lessons stay locked until you finish or abandon the round.</p>`,
    "Start",
  );
  if (!ok) return;
  try {
    const r = await api("POST", "/api/mock/start", body);
    S.mock = r.mock;
    updateMockBanner();
    await refreshList();
    renderMockRound();
  } catch (e) {
    toast(e.message, "error");
  }
}

function renderMockRound() {
  const m = S.mock;
  const passed = m.items.filter((i) => i.passed).length;
  $("#mock").innerHTML = `<h1>Mock round</h1>
    <div id="mk-clock" class="mk-clock"></div>
    <section class="card"><ul class="todos">${m.items
      .map((i) =>
        todo({ ...i, done: i.passed }, `${i.difficulty} · target ${i.minutes} min${i.passed ? ` · passed at ${fmt(i.seconds)}${i.late ? " (late)" : ""}` : ""}`),
      )
      .join("")}</ul></section>
    <p class="muted">${passed}/${m.items.length} passed. Open a problem from the list. Hints, the solution, the pattern guide, the cheat sheets and the lessons are locked.</p>
    <p><button id="mk-finish" class="primary">Finish the round</button> <button id="mk-abandon" class="ghost">Abandon</button></p>`;
  $("#mk-finish").onclick = () => endMock(false);
  $("#mk-abandon").onclick = () => endMock(true);
  updateMockBanner();
}

async function endMock(abandon) {
  const m = S.mock;
  const early = m && m.items.some((i) => !i.passed) && mockLeft(m) > 0;
  if (abandon || early) {
    const ok = await confirmDlg(
      abandon ? "Abandon the round?" : "Finish the round early?",
      `<p>${abandon ? "The round stops and is recorded as abandoned." : "Some problems are not solved yet and there is still time left."} Hints, solutions and guides unlock again.</p>`,
      abandon ? "Abandon" : "Finish",
    );
    if (!ok) return;
  }
  try {
    const r = await api("POST", "/api/mock/end", { abandon });
    S.mock = null;
    updateMockBanner();
    await refreshList();
    renderMockSetup(r.summary);
  } catch (e) {
    toast(e.message, "error");
  }
}

function renderMockSummary(s) {
  const inTime = s.items.filter((i) => i.passed && !i.late).length;
  return `<section class="card summary"><h2>Round ${s.abandoned ? "abandoned" : "finished"}: ${inTime}/${s.items.length} solved in time</h2>
    <ul class="todos">${s.items
      .map(
        (i) =>
          `<li class="todo${i.passed ? " done" : ""}"><span class="check">${i.passed ? (i.late ? "⏱" : "✓") : "✗"}</span>${exLink(i)} <span class="muted small">${
            i.passed ? `passed at ${fmt(i.seconds)}${i.late ? " (after the deadline)" : ""}` : "not solved"
          }</span></li>`,
      )
      .join("")}</ul>
    <p class="muted small">Now open each problem and compare with the reference (unlocked again). Unsolved ones stay in progress; redo them from a fresh stub later.</p></section>`;
}

// ---- flashcards

async function showQuiz() {
  showView("quiz");
  const q = S.quiz;
  let banks = [];
  try {
    banks = (await api("GET", "/api/quiz/banks")).banks;
  } catch (e) {
    toast(e.message, "error");
  }
  const gone = (file) => banks.length && file && !banks.some((b) => b.file === file); // a bank about another language
  if (gone(q.topic)) q.topic = "";
  if (gone(q.card && q.card.file)) q.card = null;
  $("#quiz").innerHTML = `<h1>Flashcards</h1>
    <div class="quiz-controls">
      <select id="qz-topic" aria-label="Question bank"><option value="">All banks</option>${banks
        .map((b) => `<option value="${b.file}"${b.file === q.topic ? " selected" : ""}>${esc(b.title)} (${b.count})</option>`)
        .join("")}</select>
      <label class="small"><input type="checkbox" id="qz-core"${q.core ? " checked" : ""}> core only</label>
      <button id="qz-browse" class="ghost">Browse this bank</button>
      <span class="spacer"></span>
      <span id="qz-score" class="muted small"></span>
    </div>
    <div id="qz-card"></div>`;
  $("#qz-topic").onchange = () => {
    q.topic = $("#qz-topic").value;
    q.exclude = [];
    nextCard();
  };
  $("#qz-core").onchange = () => {
    q.core = $("#qz-core").checked;
    q.exclude = [];
    nextCard();
  };
  $("#qz-browse").onclick = browseBank;
  updateQuizScore();
  if (q.card) renderCard();
  else nextCard();
}

function updateQuizScore() {
  const el = $("#qz-score");
  if (el) el.textContent = S.quiz.asked ? `this session: ${S.quiz.right}/${S.quiz.asked} right` : "Answer out loud first, then reveal.";
}

async function nextCard() {
  const q = S.quiz;
  const seq = (q.seq = (q.seq || 0) + 1);
  try {
    const { card } = await api("POST", "/api/quiz/next", { topic: q.topic, core: q.core, exclude: q.exclude });
    if (seq !== q.seq) return; // another bank was chosen meanwhile
    q.card = card;
    q.shown = false;
  } catch (e) {
    toast(e.message, "error");
    return;
  }
  renderCard();
}

function renderCard() {
  const q = S.quiz;
  const c = q.card;
  const box = $("#qz-card");
  if (!box) return;
  if (!c) {
    box.innerHTML = `<div class="card"><p>No more cards in this selection for now.${q.asked ? ` You answered ${q.asked} (${q.right} right).` : ""}</p><button id="qz-again" class="ghost">Start over</button></div>`;
    $("#qz-again").onclick = () => {
      q.exclude = [];
      nextCard();
    };
    return;
  }
  const rec = c.record;
  const history = rec ? `seen ${rec.seen}× · last answer ${rec.last_ok ? "right" : "missed"}` : "new card";
  box.innerHTML = `<div class="card qcard">
      <div class="muted small">${esc(c.file.replace(/^\d+_/, "").replace(/_/g, " "))} · Q${c.n} · ${c.tag} · ${history}</div>
      <div class="q md">${mdMath(c.text)}</div>${c.body ? `<div class="md">${mdMath(c.body)}</div>` : ""}
      ${
        q.shown
          ? `<div class="a md">${mdMath(c.answer)}</div>
             <div class="grade"><button id="qz-miss" class="ghost">✗ I missed it <kbd>N</kbd></button><button id="qz-ok" class="primary">✓ I got it <kbd>Y</kbd></button></div>`
          : `<button id="qz-show" class="primary">Show answer <kbd>Space</kbd></button>`
      }
    </div>`;
  renderMath(box);
  enhance(box);
  if (q.shown) {
    $("#qz-ok").onclick = () => grade(true);
    $("#qz-miss").onclick = () => grade(false);
  } else {
    $("#qz-show").onclick = () => {
      q.shown = true;
      renderCard();
    };
  }
}

async function grade(ok) {
  const q = S.quiz;
  const c = q.card;
  if (!c || !q.shown) return;
  try {
    await api("POST", "/api/quiz/answer", { key: c.key, ok });
  } catch (e) {
    toast(e.message, "error");
    return;
  }
  q.asked += 1;
  q.right += ok ? 1 : 0;
  q.exclude.push(c.key);
  updateQuizScore();
  nextCard();
}

async function browseBank() {
  const q = S.quiz;
  if (!q.topic) {
    toast("Pick one bank in the menu first.");
    return;
  }
  let cards;
  try {
    cards = (await api("GET", `/api/quiz/bank/${q.topic}`)).cards;
  } catch (e) {
    toast(e.message, "error");
    return;
  }
  const box = $("#qz-card");
  box.innerHTML =
    `<p class="muted small">${cards.length} questions: click one to open its answer. <button class="link" id="qz-back">Back to flashcards</button></p>` +
    cards
      .map((c) => `<details class="qbrowse"><summary><b>Q${c.n}.</b> ${esc(c.text)} <span class="muted small">${c.tag}</span></summary><div class="md">${mdMath(c.body ? `${c.body}\n\n${c.answer}` : c.answer)}</div></details>`)
      .join("");
  renderMath(box);
  enhance(box);
  $("#qz-back").onclick = () => renderCard();
}

async function route() {
  const id = decodeURIComponent(location.hash.slice(1)) || "today";
  if (id === "learn" || id.startsWith("learn/")) {
    if (S.dirty) await save(true);
    await routeLearn(id.split("/").slice(1)); // learn.js: course map, a lesson, or the lesson review
  } else if (VIEWS.includes(id)) {
    if (S.dirty) await save(true);
    await { today: showToday, progress: showProgress, mock: showMock, quiz: showQuiz, cheatsheets: showCheatsheets }[id]();
  } else if (!S.detail || S.detail.id !== id) {
    await openExercise(id);
  }
}

// ----------------------------------------------------------------------------- resizable sidebars

// Drag the handle on a sidebar's inner border (or focus it and press ←/→, Home, End); double-click resets the width.
// Widths are remembered in this browser. style.css holds the defaults and the limits (--sidebar-min, --panel-min, and
// --center-min, which the editor column between them always keeps).

const WIDTH_VARS = { sidebar: "--sidebar-w", panel: "--panel-w" };
const WIDTHS_KEY = "gym.widths";
const rootStyle = document.documentElement.style;
const cssPx = (name) => parseFloat(getComputedStyle(document.documentElement).getPropertyValue(name)) || 0;

function loadWidths() {
  let saved = null;
  try {
    saved = JSON.parse(localStorage.getItem(WIDTHS_KEY));
  } catch (_) {
    /* storage blocked or unreadable: keep the defaults */
  }
  for (const [pane, prop] of Object.entries(WIDTH_VARS)) {
    if (Number.isFinite(saved?.[pane])) rootStyle.setProperty(prop, `${saved[pane]}px`);
  }
}

function saveWidths() {
  const widths = {};
  for (const [pane, prop] of Object.entries(WIDTH_VARS)) {
    const w = parseFloat(rootStyle.getPropertyValue(prop));
    if (Number.isFinite(w)) widths[pane] = w;
  }
  try {
    localStorage.setItem(WIDTHS_KEY, JSON.stringify(widths));
  } catch (_) {
    /* not remembered, but the layout still works */
  }
}

// [min, max] width for a pane now: the max leaves the editor column --center-min next to the other aside.
function paneLimits(pane) {
  const layout = $(".layout");
  const cols = getComputedStyle(layout).gridTemplateColumns.split(" ").map(parseFloat); // sidebar, center[, panel]
  const other = pane === "sidebar" ? cols[2] || 0 : cols[0];
  const min = cssPx(`--${pane}-min`);
  return [min, Math.max(min, layout.clientWidth - other - cssPx("--center-min"))];
}

function initResizers() {
  loadWidths();
  document.querySelectorAll(".gutter").forEach((g) => {
    const pane = g.dataset.pane;
    const el = $(`#${pane}`);
    const dir = pane === "sidebar" ? 1 : -1; // moving the border right widens the sidebar but narrows the panel
    const width = () => el.getBoundingClientRect().width;
    const aria = (min, max, now) => {
      g.setAttribute("aria-valuemin", Math.round(min));
      g.setAttribute("aria-valuemax", Math.round(max));
      g.setAttribute("aria-valuenow", Math.round(now));
    };
    const sync = () => aria(...paneLimits(pane), width());
    const setWidth = (w) => {
      const [min, max] = paneLimits(pane);
      w = Math.round(Math.min(Math.max(w, min), max));
      rootStyle.setProperty(WIDTH_VARS[pane], `${w}px`);
      aria(min, max, w);
    };
    let drag = null;
    g.onpointerdown = (e) => {
      if (e.button !== 0) return;
      e.preventDefault(); // no text selection, and the editor keeps the focus
      g.setPointerCapture(e.pointerId);
      drag = { x: e.clientX, w: width() };
      g.classList.add("dragging");
      document.body.classList.add("resizing");
    };
    g.onpointermove = (e) => drag && setWidth(drag.w + dir * (e.clientX - drag.x));
    g.onlostpointercapture = () => {
      drag = null;
      g.classList.remove("dragging");
      document.body.classList.remove("resizing");
      saveWidths();
    };
    g.ondblclick = () => {
      rootStyle.removeProperty(WIDTH_VARS[pane]);
      saveWidths();
      sync();
    };
    g.onfocus = sync;
    g.onkeydown = (e) => {
      const step = { ArrowLeft: -16, ArrowRight: 16, Home: -Infinity, End: Infinity }[e.key];
      if (step === undefined) return;
      e.preventDefault();
      setWidth(width() + dir * step);
      saveWidths();
    };
  });
  // The panel's cheat sheet search bar sticks below the panel's tab bar, which wraps onto two rows when narrow.
  const tabbar = $("#panel .tabbar");
  new ResizeObserver(() => $("#panel").style.setProperty("--tabbar-h", `${tabbar.offsetHeight}px`)).observe(tabbar);
}

// ----------------------------------------------------------------------------- start

function init() {
  initResizers();
  initEditor();
  initTry();
  $("#btn-start").onclick = () => startClock(false);
  $("#btn-save").onclick = () => save(false);
  $("#btn-run").onclick = runTests;
  $("#btn-reset").onclick = resetExercise;
  $("#btn-solution").onclick = showSolution;
  document.querySelectorAll("[data-ptab]").forEach((b) => (b.onclick = () => setPanelTab(b.dataset.ptab)));
  document.querySelectorAll("[data-btab]").forEach((b) => (b.onclick = () => setBottomTab(b.dataset.btab)));
  $("#filter").addEventListener("input", renderTree);
  $("#filter-status").onchange = $("#filter-diff").onchange = renderTree;
  $("#btn-side-close").onclick = closeSide;
  $("#lang").onchange = (e) => setLanguage(e.target.value);
  document.addEventListener("click", (e) => {
    const b = e.target.closest("[data-given]");
    if (b) showGiven(b.dataset.given);
  });
  document.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && !e.shiftKey && !e.altKey && e.key.toLowerCase() === "k" && !e.defaultPrevented) {
      e.preventDefault();
      focusCheat();
      return;
    }
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.closest(".CodeMirror");
    if (!$("#view-quiz").hidden && !typing && !e.metaKey && !e.ctrlKey && S.quiz.card) {
      if (e.key === " " && !S.quiz.shown) {
        e.preventDefault();
        S.quiz.shown = true;
        renderCard();
      } else if (S.quiz.shown && (e.key === "y" || e.key === "n")) {
        grade(e.key === "y");
      }
      return;
    }
    if (e.key === "Escape" && S.side && !e.defaultPrevented && !$("dialog[open]")) {
      closeSide();
      return;
    }
    if (e.defaultPrevented || !S.detail) return; // the editor already handled it
    const mod = e.metaKey || e.ctrlKey;
    if (mod && e.key.toLowerCase() === "s") {
      e.preventDefault();
      save(false);
    } else if (mod && e.key === "Enter") {
      e.preventDefault();
      runTests();
    }
  });
  window.addEventListener("beforeunload", () => {
    if (!S.dirty || !S.detail) return;
    fetch(`/api/exercise/${S.detail.id}/code`, {
      method: "PUT",
      keepalive: true,
      headers: { "X-Gym-Token": TOKEN, "Content-Type": "application/json" },
      body: JSON.stringify({ code: getCode(), base: S.hash }),
    });
  });
  // on a phone the list of exercises is folded away behind this button (style.css); choosing one folds it again
  const showList = (open) => {
    document.body.classList.toggle("list-open", open);
    $("#btn-list").setAttribute("aria-expanded", String(open));
  };
  document.querySelectorAll("#side-mode button").forEach((b) => {
    b.onclick = () => {
      setSideMode(b.dataset.mode);
      renderTree();
    };
  });
  $("#btn-list").onclick = () => showList(!document.body.classList.contains("list-open"));
  window.addEventListener("hashchange", () => {
    showList(false);
    route();
  });
  setInterval(tick, 1000);
  setInterval(updateMockBanner, 1000);
  refreshMock();
  refreshList().then(route);
}

init();
