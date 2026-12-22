import { template } from "./clean.js";
import { check } from "./match.js";
import { EXAMPLE_MESSAGES, FAMILY_NAMES, TEXT, TRICKS } from "./text.js";
import { drawTree, escape, formatDate } from "./tree.js";

const $ = (id) => document.getElementById(id);
const WORD = /\[[a-z:]+\]|[\p{L}\p{M}\p{N}_]+/gu;
const PLACEHOLDER_NAMES = {
  en: { amount: "amount", number: "number", email: "email", upi: "UPI ID", link: "link" },
  hi: { amount: "रकम", number: "नंबर", email: "ईमेल", upi: "UPI ID", link: "लिंक" },
};

let index = null;
let lang = localStorage.getItem("lang") ?? "en";
let current = null; // { text, result, selected }
let loadFailed = false;

const t = () => TEXT[lang];
const date = (iso) => formatDate(iso, lang);
const changesHtml = (v) =>
  v.changes.length
    ? `<ul class="chips">${v.changes.map((c) => `<li>${escape(c[lang])}</li>`).join("")}</ul>`
    : `<p class="quiet">${t().firstVersion}</p>`;

function familyName(familyId) {
  const family = index.families.find((f) => f.id === familyId);
  const root = index.versions[family.root];
  // Until multilingual families exist, a Hindi version can form its own family; name it so.
  const suffix = root.language === "hindi" ? t().hindiVersion : "";
  return (FAMILY_NAMES[root.family_hint]?.[lang] ?? root.sample.split(" ").slice(0, 5).join(" ") + "…") + suffix;
}

function versionName(vid) {
  const v = index.versions[vid];
  return v.changes[0]?.[lang] ?? t().startedHere;
}

function showPlaceholders(tpl) {
  return escape(tpl).replace(/\[([a-z]+)(?::[a-z]+)?\]/g, (_, kind) => `<span class="ph">${PLACEHOLDER_NAMES[lang][kind] ?? kind}</span>`);
}

// Marks the words of the user's message that the closest known version does not have.
function markNew(text, versionTemplate) {
  const known = new Set(versionTemplate.match(WORD));
  return text
    .split(/(\s+)/u)
    .map((part) => {
      if (!part.trim()) return part;
      const fresh = (template(part).match(WORD) ?? []).some((w) => !known.has(w));
      return fresh ? `<mark>${escape(part)}</mark>` : escape(part);
    })
    .join("");
}

function versionDetail(vid) {
  const v = index.versions[vid];
  const tricks = v.tricks.length
    ? `<h4>${t().tricksHere}</h4><ul class="tricks">${v.tricks.map((k) => `<li>${TRICKS[k][lang]}</li>`).join("")}</ul>`
    : "";
  return `
    <p class="meta">${t().channel[v.channel] ?? escape(v.channel)} · ${t().versionSeen(date(v.first_seen), date(v.last_seen))}</p>
    <p class="meta"><span class="status ${v.status}">${t().status[v.status]}</span> ${t().reports(v.reports)}</p>
    <p class="bubble">${showPlaceholders(v.sample)}</p>
    <h4>${t().changedHere}</h4>${changesHtml(v)}${tricks}`;
}

function relativesList(result) {
  return result.relatives
    .map((r) => {
      const hint = (fid) => index.versions[index.families.find((f) => f.id === fid).root].family_hint;
      const ownFamily = !result.best || hint(r.family) === hint(index.versions[result.best].family);
      const name = ownFamily ? versionName(r.version) : `${familyName(r.family)} (${t().otherFamily})`;
      const pct = Math.round(r.similarity * 100);
      return `<li><span>${escape(name)}</span><b>${pct}%</b><i style="--w:${pct}%"></i></li>`;
    })
    .join("");
}

// Which example button belongs to which hand-labelled family.
const EXAMPLE_FOR = { kyc_pan: 0, job_task: 1, electricity: 2 };

function renderFamilies() {
  $("family-list").innerHTML = index.families
    .map((f) => {
      const hint = index.versions[f.root].family_hint;
      const spreading = f.versions.filter((id) => index.versions[id].status === "spreading").length;
      const example = EXAMPLE_FOR[hint];
      return `<article class="family card">
        <svg id="fam-${f.id}" class="mini" aria-hidden="true"></svg>
        <h3>${escape(familyName(f.id))}</h3>
        <p class="quiet">${t().familyLine(f.versions.length, f.reports, spreading)}</p>
        ${example === undefined ? "" : `<button type="button" class="try-family" data-example="${example}">${t().tryFamily}</button>`}
      </article>`;
    })
    .join("");
  for (const f of index.families) drawTree($(`fam-${f.id}`), index, f.id, null, null, lang, t(), false);
}

function render() {
  document.documentElement.lang = lang;
  for (const el of document.querySelectorAll("[data-t]")) el.textContent = t()[el.dataset.t];
  $("message").placeholder = t().placeholder;
  $("examples").innerHTML = t().examples.map((label, i) => `<button type="button" data-example="${i}">${label}</button>`).join("");
  $("result").innerHTML = loadFailed ? `<p class="hint">${t().loadError}</p>` : current ? resultHtml() : "";
  if (index) renderFamilies();
  if (current?.result.status === "match") drawSelection();
}

function drawSelection() {
  const family = index.versions[current.result.best].family;
  drawTree($("tree"), index, family, current.result.best, current.selected, lang, t());
  $("detail").innerHTML = versionDetail(current.selected);
}

function resultHtml() {
  const { text, result } = current;
  if (result.status === "no_text") return `<p class="hint">${t().noText}</p>`;
  if (result.status === "too_short") return `<p class="hint">${t().tooShort}</p>`;

  const doList = `<section class="card"><h2>${t().doTitle}</h2><ol class="do">${t().do.map((d) => `<li>${d}</li>`).join("")}</ol></section>`;
  const how12 = `
    <li><h3>${t().how1}</h3><p class="quiet">${t().how1Hint}</p><p class="tpl">${showPlaceholders(result.template)}</p></li>
    <li><h3>${t().how2}</h3><p class="quiet">${t().how2Hint}</p><ul class="bars">${relativesList(result)}</ul></li>`;

  if (result.status === "no_family") {
    return `
      <section class="verdict unsure"><span class="pill">${t().verdict["not sure"]}</span><p>${t().noFamily}</p></section>
      <section class="card"><h2>${t().howTitle}</h2><ol class="how">${how12}</ol></section>${doList}`;
  }

  const best = index.versions[result.best];
  const family = index.families.find((f) => f.id === best.family);
  return `
    <section class="verdict"><span class="pill">${t().verdict[result.confidence_label]}</span>
      <p><b>${escape(t().belongsTo(familyName(best.family)))}</b><br><span class="quiet">${t().familyStats(family.versions.length, family.reports)}</span></p></section>
    <section class="card tree-card"><h2>${t().treeTitle}</h2><p class="quiet">${t().treeHint}</p>
      <div class="tree-wrap"><div><svg id="tree" role="group" aria-label="${escape(t().treeTitle)}"></svg>
      <p class="legend">${t().legend}</p></div><div id="detail" class="detail"></div></div></section>
    <div class="pair"><section class="card"><h2>${t().yourMessage}</h2><p class="bubble mine">${markNew(text, best.template)}</p>
      <p class="quiet">${t().yourMessageHint}</p></section>${doList}</div>
    <section class="card"><h2>${t().howTitle}</h2><ol class="how">${how12}
      <li><h3>${t().how3}</h3>${changesHtml(best)}</li>
      <li><h3>${t().how4}</h3><p>${escape(t().how4Text(versionName(result.best)))}</p></li></ol></section>`;
}

function run(text) {
  const result = check(text, index);
  current = { text, result, selected: result.best };
  render();
  const v = result.confidence_label ? t().verdict[result.confidence_label] : "";
  $("status").textContent = v || (result.status === "no_text" ? t().noText : t().tooShort);
  $("result").scrollIntoView({ behavior: "smooth", block: "start" });
}

$("form").addEventListener("submit", (e) => {
  e.preventDefault();
  if (index) run($("message").value);
});
function tryExample(e) {
  const i = e.target.closest?.("[data-example]")?.dataset.example;
  if (i === undefined || !index) return;
  $("message").value = EXAMPLE_MESSAGES[i];
  run(EXAMPLE_MESSAGES[i]);
}
$("examples").addEventListener("click", tryExample);
$("families").addEventListener("click", tryExample);
$("lang").addEventListener("click", () => {
  lang = lang === "en" ? "hi" : "en";
  localStorage.setItem("lang", lang);
  render();
});
function pickFruit(e) {
  const fruit = e.target.closest?.(".fruit");
  if (!fruit || (e.type === "keydown" && e.key !== "Enter" && e.key !== " ")) return;
  e.preventDefault();
  current.selected = fruit.dataset.vid;
  drawSelection();
  $("tree").querySelector(`[data-vid="${current.selected}"]`)?.focus();
}
$("result").addEventListener("click", pickFruit);
$("result").addEventListener("keydown", pickFruit);

render();
fetch("data/index.json")
  .then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.status))))
  .then(
    (data) => {
      index = data;
      $("check").disabled = false;
      $("banner").hidden = !data.example;
      renderFamilies();
    },
    () => {
      loadFailed = true;
      render();
    },
  )
  .then(() => {
    // A message can arrive in the #text= part of the link, which browsers never send to the server.
    const shared = new URLSearchParams(location.hash.slice(1)).get("text");
    if (index && shared) {
      $("message").value = shared;
      run(shared);
    }
  });
