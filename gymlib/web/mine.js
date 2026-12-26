"use strict";

// What the learner has made: the "My code" tab, the next language after a pass, and takeaways. Loaded before app.js
// and uses its helpers (S, $, api, esc, toast, fmtDate, codeHtml, confirmDlg) when its functions run.

// ----------------------------------------------------------------------------- my code

function renderMineTab() {
  const d = S.detail;
  const tab = $('[data-ptab="mine"]');
  tab.hidden = !d.mine;
  $("#mine-count").textContent = d.mine || "";
  if (!d.mine && S.panelTab === "mine") setPanelTab("problem");
}

const mineLabel = (e) => {
  const when = e.date ? ` · ${fmtDate(e.date)}` : "";
  if (e.kind === "now") return `<b>${esc(e.name)}</b> <span class="muted small">${e.passed ? `passed${when}` : "in progress"}</span>`;
  return `<b>${esc(e.name)}</b> <span class="muted small">earlier attempt${when}${e.passed ? " · passed" : " · not passed"}</span>`;
};

async function loadMine() {
  const d = S.detail;
  const box = $("#mine");
  let entries;
  try {
    entries = (await api("GET", `/api/exercise/${encodeURIComponent(d.id)}/mine`)).entries;
  } catch (e) {
    box.innerHTML = `<p class="lock">${esc(e.message)}</p>`;
    return;
  }
  if (S.detail !== d) return;
  const others = d.languages.length ? " in every language" : "";
  box.innerHTML = `<p class="muted small">Your own answers to this problem${others}, and the attempts that a reset has put away. The code in the editor is not listed.</p>`;
  entries.forEach((e, i) => {
    const item = document.createElement("details");
    item.className = "mine-item";
    item.open = i === 0 && !e.peek;
    item.innerHTML = `<summary>${mineLabel(e)}</summary>`;
    const show = (code) => {
      const pre = document.createElement("pre");
      pre.innerHTML = `<code class="hl">${window.CodeMirror ? codeHtml(code, e.lang) : esc(code)}</code>`;
      item.append(pre);
    };
    if (e.code !== null) show(e.code);
    else {
      const ask = document.createElement("p");
      ask.className = "small";
      ask.innerHTML = `You had solved the problem in ${esc(e.name)} by then, and you are to write it again. Looking at this counts as a look at the solution. <button class="link">Show it anyway</button>`;
      ask.querySelector("button").onclick = async () => {
        const ok = await confirmDlg(
          "Look at your earlier answer?",
          `<p>You learn more by finding it again. If you look now, your next pass in ${esc(e.name)} counts as "peeked" and the exercise comes back in 2 days.</p>`,
          "Show it",
        );
        if (!ok) return;
        try {
          const r = await api("POST", `/api/exercise/${encodeURIComponent(d.id)}/mine`, { key: e.key });
          ask.remove();
          show(r.code);
          if (S.detail === d && e.lang === d.lang) d.solution_seen = true;
        } catch (err) {
          toast(err.message, "error");
        }
      };
      item.append(ask);
    }
    box.append(item);
  });
  if (!entries.length) box.innerHTML += `<p class="muted">Nothing here yet.</p>`;
}

// ----------------------------------------------------------------------------- after a pass

// The languages in which this problem is still open: writing it again while the idea is fresh leaves only the language.
function nextLanguages(d) {
  const open = d.languages.filter((v) => v.key !== d.lang && v.status !== "solved" && v.status !== "due");
  if (!open.length || d.locked) return "";
  const buttons = open.map((v) => `<button class="link" data-next-lang="${v.key}">${esc(v.name)}</button>`).join(" or ");
  return `<div class="next">The idea is fresh: now write it in ${buttons}, with your ${esc(LANGS[d.lang].name)} answer beside the editor.</div>`;
}

function wireNextLanguages(box) {
  box.querySelectorAll("[data-next-lang]").forEach((b) => {
    b.onclick = () => {
      S.panelTab = "mine";
      setLanguage(b.dataset.nextLang);
    };
  });
}

// ----------------------------------------------------------------------------- takeaways

// One line in the learner's own words. `before` is what they wrote after an earlier pass.
function takeawayForm(id, text, label) {
  return `<form class="takeaway" data-takeaway="${esc(id)}"><label>${label}
    <input type="text" maxlength="300" value="${esc(text)}" placeholder="for example: what I store, and why one pass is enough"></label>
    <button class="ghost" type="submit">Keep</button> <span class="muted small" role="status"></span></form>`;
}

function wireTakeaways(box) {
  box.querySelectorAll("form[data-takeaway]").forEach((form) => {
    const input = form.querySelector("input");
    const said = form.querySelector("[role=status]");
    let kept = input.value;
    input.oninput = () => (said.textContent = input.value === kept ? "" : "not kept yet");
    form.onsubmit = async (ev) => {
      ev.preventDefault();
      try {
        const r = await api("PUT", `/api/exercise/${encodeURIComponent(form.dataset.takeaway)}/takeaway`, { text: input.value });
        kept = input.value = r.takeaway ? r.takeaway.text : "";
        said.textContent = kept ? "✓ kept: you will see it after your next pass" : "removed";
      } catch (e) {
        toast(e.message, "error");
      }
    };
  });
}
