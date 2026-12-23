import { template } from "./clean.js";
import { check } from "./match.js";
import { EXAMPLE_MESSAGES, FAMILY_NAMES, SIGN_NAMES, TEXT, TRICKS } from "./text.js";
import { readImage } from "./ocr.js";
import { drawGrove, drawTree, escape, formatDate, subtree } from "./tree.js";

const $ = (id) => document.getElementById(id);
const WORD = /\[[a-z:]+\]|[\p{L}\p{M}\p{N}_]+/gu;
const PLACEHOLDER_NAMES = {
  en: { amount: "amount", number: "number", email: "email", upi: "UPI ID", link: "link", handle: "username" },
  hi: { amount: "रकम", number: "नंबर", email: "ईमेल", upi: "UPI ID", link: "लिंक", handle: "यूज़रनेम" },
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
    : `<p class="quiet">${v.parent ? t().smallChanges : t().firstVersion}</p>`;

function familyName(familyId) {
  const family = index.families.find((f) => f.id === familyId);
  const root = index.versions[family.root];
  // Until multilingual families exist, a Hindi version can form its own family; name it so.
  const suffix = root.language === "hindi" ? t().hindiVersion : "";
  return (FAMILY_NAMES[family.label]?.[lang] ?? t().unnamed) + suffix;
}

function versionName(vid) {
  const v = index.versions[vid];
  return v.parent ? (v.changes[0]?.[lang] ?? t().laterVersion) : t().startedHere;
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

const ICON = {
  alert: '<svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="28" fill="#ff6b5b" stroke="#2b2b3a" stroke-width="3.5"/><rect x="28" y="15" width="8" height="23" rx="4" fill="#2b2b3a"/><circle cx="32" cy="47" r="4.6" fill="#2b2b3a"/></svg>',
  unsure: '<svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="28" fill="#ffd36b" stroke="#2b2b3a" stroke-width="3.5"/><path d="M24 25 a8 8 0 1 1 11 7.5 c-2.4 1 -3 2.4 -3 5" fill="none" stroke="#2b2b3a" stroke-width="5" stroke-linecap="round"/><circle cx="32" cy="47" r="4" fill="#2b2b3a"/></svg>',
  cross: '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="9" fill="#ffd2cc" stroke="#2b2b3a" stroke-width="1.6"/><path d="M6.8 6.8 L13.2 13.2 M13.2 6.8 L6.8 13.2" stroke="#2b2b3a" stroke-width="2" stroke-linecap="round"/></svg>',
  leaves: '<svg viewBox="0 0 28 20" aria-hidden="true"><circle cx="8" cy="12" r="6" fill="#7cc66b" stroke="#2b2b3a" stroke-width="1.6"/><circle cx="20" cy="12" r="6" fill="#7cc66b" stroke="#2b2b3a" stroke-width="1.6"/><circle cx="14" cy="7" r="6" fill="#7cc66b" stroke="#2b2b3a" stroke-width="1.6"/></svg>',
  pale: '<svg viewBox="0 0 28 20" aria-hidden="true"><path d="M3 17 C10 15 16 9 25 4" fill="none" stroke="#2b2b3a" stroke-width="6" stroke-linecap="round"/><path d="M3 17 C10 15 16 9 25 4" fill="none" stroke="#e2d3c2" stroke-width="3" stroke-linecap="round"/></svg>',
  glow: '<svg viewBox="0 0 28 20" aria-hidden="true"><circle cx="14" cy="10" r="8.5" fill="none" stroke="#ff6b5b" stroke-width="1.6" opacity="0.6"/><circle cx="14" cy="10" r="5.5" fill="#ff6b5b" stroke="#2b2b3a" stroke-width="1.6"/></svg>',
};

function versionDetail(vid) {
  const v = index.versions[vid];
  const tricks = v.tricks.length
    ? `<h4>${t().tricksHere}</h4><ul class="tricks">${v.tricks.map((k) => `<li>${TRICKS[k][lang]}</li>`).join("")}</ul>`
    : "";
  return `
    <div class="detail-head"><h3>${escape(versionName(vid))}</h3><span class="status ${v.status}">${t().status[v.status]}</span></div>
    <p class="meta">${t().channel[v.channel] ?? escape(v.channel)} · ${t().versionSeen(date(v.first_seen), date(v.last_seen))} · ${t().reports(v.reports)}</p>
    <p class="bubble">${showPlaceholders(v.sample)}</p>
    <h4>${t().changedHere}</h4>${changesHtml(v)}${tricks}`;
}

function relativesList(result) {
  return result.relatives
    .map((r) => {
      const label = (fid) => index.families.find((f) => f.id === fid).label;
      const mine = result.best && index.versions[result.best].family;
      // A same-label family counts as the same scam (for example its Hindi version, until families are multilingual).
      const ownFamily = !mine || r.family === mine || (label(r.family) !== "" && label(r.family) === label(mine));
      const name = ownFamily ? versionName(r.version) : `${familyName(r.family)} (${t().otherFamily})`;
      const pct = Math.round(r.similarity * 100);
      return `<li><span>${escape(name)}</span><b>${pct}%</b><i style="--w:${pct}%"></i></li>`;
    })
    .join("");
}

// Which example button belongs to which hand-labelled family.
const EXAMPLE_FOR = { bank_kyc: 0, job_task: 1, parcel_address: 2 };
// The hill has room for this many trees: the biggest named families.
const GROVE_SIZE = 4;

function renderGrove() {
  const named = index.families.filter((f) => FAMILY_NAMES[f.label]);
  const biggest = [...named].sort((a, b) => b.reports - a.reports || (a.id < b.id ? -1 : 1)).slice(0, GROVE_SIZE);
  const families = biggest.map((f) => {
    const spreading = f.versions.filter((id) => index.versions[id].status === "spreading").length;
    return {
      id: f.id,
      reports: f.reports,
      name: SIGN_NAMES[f.label][lang] + (index.versions[f.root].language === "hindi" ? t().hindiShort : ""),
      example: EXAMPLE_FOR[f.label],
      spreading: spreading ? t().spreadingNow(spreading) : null,
    };
  });
  drawGrove($("grove"), index, families, lang, t());
}

// Invented example data says so; real data says where it comes from.
function renderBanner() {
  $("banner").hidden = false;
  if (index.example) return;
  const years = Object.values(index.versions).map((v) => v.first_seen.slice(0, 4)).sort();
  $("banner").innerHTML = `<span class="tag">${t().realTag}</span> ${escape(t().bannerReal(index.messages, years[0], years.at(-1)))}`;
}

function render() {
  document.documentElement.lang = lang;
  for (const el of document.querySelectorAll("[data-t]")) el.textContent = t()[el.dataset.t];
  if (index) renderBanner();
  $("message").placeholder = t().placeholder;
  $("examples").innerHTML = t().examples.map((label, i) => `<button type="button" data-example="${i}">${label}</button>`).join("");
  $("result").innerHTML = loadFailed ? `<div class="wrap"><p class="hint">${t().loadError}</p></div>` : current ? resultHtml() : "";
  if (index) renderGrove();
  if (current?.result.status === "match") drawSelection();
}

// A big family shows the user's line and its most reported versions first; a button shows all.
const FOCUS_SIZE = 10;

function drawSelection() {
  const family = index.versions[current.result.best].family;
  const total = index.families.find((f) => f.id === family).versions.length;
  const keep = current.full ? null : subtree(index, family, FOCUS_SIZE, [current.result.best, current.selected]);
  const shown = keep ? keep.size : total;
  drawTree($("tree"), index, family, current.result.best, current.selected, lang, t(), shown < total ? keep : null);
  $("tree-count").innerHTML = shown < total || current.full
    ? `${escape(current.full ? t().treeAll(total) : t().treeCount(shown, total))} <button type="button" id="tree-all" class="text-button">${current.full ? t().showFewer : t().showAll}</button>`
    : "";
  $("detail").innerHTML = versionDetail(current.selected);
}

// The verdict card leads with the scam category and its advice when checking found one.
// Without one, the verdict itself is the heading.
function categoryHtml(kind, verdict, result, lead = "") {
  const steps = t().firstSteps.map((step) => `<li>${ICON.cross}${step}</li>`).join("");
  const c = result.category ? index.categories[result.category.id] : null;
  const head = c ? `<p class="kicker">${verdict}</p>` : `<h2>${verdict}</h2>`;
  const body = c
    ? `${lead}<h2>${escape(c[lang].name)}</h2>
       ${c.first_seen ? `<p class="since">${escape(t().since(date(c.first_seen), c.reports))}</p>` : ""}
       <div class="advice"><h3>${t().spotTitle}</h3><p>${escape(c[lang].spot)}</p>
       <h3>${t().doTitle}</h3><p>${escape(c[lang].do)}</p></div>`
    : lead;
  return `<section class="verdict sticker ${kind}">
    <div class="verdict-head"><div class="badge">${kind === "unsure" ? ICON.unsure : ICON.alert}</div>${head}</div>
    ${body}
    <ul class="first-steps">${steps}</ul>
    <p class="lost">${t().lostBefore} <a class="call" href="tel:1930">1930</a> ${t().lostAfter}</p></section>`;
}

// The rolling hill every scene stands on; it stretches edge to edge at any width.
const HILL = `<svg class="hill" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 52 C220 8 420 40 640 30 S1080 -4 1440 40 V121 H0 Z" fill="#bfe3a6"/><path d="M0 52 C220 8 420 40 640 30 S1080 -4 1440 40" fill="none" stroke="#2b2b3a" stroke-width="2.5" vector-effect="non-scaling-stroke"/></svg>`;

function storyHtml(parts) {
  return `<section class="story"><div class="wrap">${parts}</div></section>`;
}

function resultHtml() {
  const { text, result } = current;
  if (result.status === "no_text") return `<div class="wrap"><p class="hint">${t().noText}</p></div>`;
  if (result.status === "too_short") return `<div class="wrap"><p class="hint">${t().tooShort}</p></div>`;

  const doBlock = `<section class="block"><h2>${t().afterTitle}</h2><ol class="do">${t().after.map((d) => `<li>${d}</li>`).join("")}</ol></section>`;
  const how12 = `
    <li><h3>${t().how1}</h3><p class="quiet">${t().how1Hint}</p><p class="tpl">${showPlaceholders(result.template)}</p></li>
    <li><h3>${t().how2}</h3><p class="quiet">${t().how2Hint}</p><ul class="bars">${relativesList(result)}</ul></li>
    ${result.words === null ? "" : `<li><h3>${t().wordsTitle}</h3><p>${result.words > index.verdict_model.likely_above ? t().wordsScam : t().wordsNormal}</p></li>`}`;

  if (result.status === "no_family") {
    // No family matched. The words alone can still say scam; the category, if any, gives the advice.
    const scam = result.confidence_label !== "not sure";
    const lead = result.category ? t().looksLike : scam ? t().noFamilyScam : t().noFamily;
    return `<section class="scene">${HILL}<div class="wrap scene-solo">${categoryHtml(scam ? "alert" : "unsure", t().verdict[result.confidence_label], result, `<p class="looks">${lead}</p>`)}</div></section>
      ${storyHtml(`<section class="block how-block"><h2>${t().howTitle}</h2><ol class="how">${how12}</ol></section>${doBlock}`)}`;
  }

  const best = index.versions[result.best];
  const family = index.families.find((f) => f.id === best.family);
  const familyLine = `<p class="verdict-family">${t().partOfBefore}<b>${escape(familyName(best.family))}</b>${t().partOfAfter}</p>
    <p class="quiet">${t().familyStats(family.versions.length, family.reports)}</p>`;
  const legend = `<ul class="legend">
      <li>${ICON.glow}${t().legendYou}</li><li>${ICON.leaves}${t().legendLeaves}</li><li>${ICON.pale}${t().legendStopped}</li></ul>`;
  return `
    <section class="scene">${HILL}
      <div class="wrap scene-grid">
        ${categoryHtml("alert", t().verdict[result.confidence_label], result)}
        <div class="stage">
          <div class="stage-head"><h2>${t().proofTitle}</h2>${familyLine}<p>${t().treeHint}</p><p id="tree-count" class="tree-count"></p></div>
          <svg id="tree" role="group" aria-label="${escape(t().treeTitle)}"></svg>
        </div>
        <aside id="detail" class="detail sticker" aria-live="off"></aside>
      </div>
    </section>
    <div class="ground"><div class="wrap">${legend}</div></div>
    ${storyHtml(`
      <div class="story-grid">
        <section class="block"><h2>${t().yourMessage}</h2><p class="bubble mine">${markNew(text, best.template)}</p>
          <p class="quiet">${t().yourMessageHint}</p></section>
        ${doBlock}
      </div>
      <section class="block how-block"><h2>${t().howTitle}</h2><ol class="how">${how12}
        <li><h3>${t().how3}</h3>${changesHtml(best)}</li>
        <li><h3>${t().how4}</h3><p>${escape(t().how4Text(versionName(result.best)))}</p></li></ol></section>`)}`;
}

function run(text) {
  const result = check(text, index);
  current = { text, result, selected: result.best };
  render();
  $("result").classList.remove("reveal");
  void $("result").offsetWidth;
  $("result").classList.add("reveal");
  // Only a fresh check animates; later redraws (language, fruit taps) appear at once.
  setTimeout(() => $("result").classList.remove("reveal"), 900);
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

// A screenshot (picked, pasted or dropped) is read on the phone, then checked like pasted text.
async function readShot(file) {
  if (!file?.type.startsWith("image/") || $("shot").disabled) return;
  const status = $("shot-status");
  $("shot").disabled = $("check").disabled = true;
  try {
    const text = (await readImage(file, (stage, p) => {
      status.textContent = t()[stage === "reading" ? "shotReading" : "shotLoading"](Math.round(p * 100));
    })).trim();
    if (!text) throw new Error("no text found");
    status.textContent = t().shotHint;
    $("message").value = text;
    if (index) run(text);
  } catch (err) {
    console.error("Screenshot reading failed:", err);
    status.textContent = t().shotFailed;
  } finally {
    $("shot").disabled = false;
    $("check").disabled = !index;
    $("shot").value = "";
  }
}

$("shot").addEventListener("change", (e) => readShot(e.target.files[0]));
$("message").addEventListener("paste", (e) => {
  const file = [...e.clipboardData.files].find((f) => f.type.startsWith("image/"));
  if (file) {
    e.preventDefault();
    readShot(file);
  }
});
$("form").addEventListener("dragover", (e) => e.preventDefault());
$("form").addEventListener("drop", (e) => {
  e.preventDefault();
  readShot(e.dataTransfer.files[0]);
});
$("grove").addEventListener("click", tryExample);
$("grove").addEventListener("keydown", (e) => {
  if (e.key === "Enter" || e.key === " ") {
    e.preventDefault();
    tryExample(e);
  }
});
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
$("result").addEventListener("click", (e) => {
  if (!e.target.closest?.("#tree-all")) return;
  current.full = !current.full;
  drawSelection();
  $("tree-all").focus();
});
$("result").addEventListener("keydown", pickFruit);

render();
fetch("data/index.json")
  .then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.status))))
  .then(
    (data) => {
      index = data;
      $("check").disabled = false;
      renderBanner();
      renderGrove();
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
    return receiveShare();
  });

// The Android share menu posts to ./share; sw.js keeps the text or picture in this phone's cache
// and opens the page with ?shared=1. The page reads it, deletes it, and checks it.
async function receiveShare() {
  if (!new URLSearchParams(location.search).has("shared") || !("caches" in window)) return;
  history.replaceState(null, "", location.pathname);
  const cache = await caches.open("banyan-shared");
  const [image, text] = await Promise.all([cache.match("image"), cache.match("text")]);
  await caches.delete("banyan-shared");
  if (image) return readShot(new File([await image.blob()], "shared", { type: image.headers.get("content-type") }));
  const shared = (await text?.text())?.trim();
  if (shared) {
    $("message").value = shared;
    if (index) run(shared);
  }
}

navigator.serviceWorker?.register("sw.js").catch((err) => console.error("Share menu setup failed:", err));
