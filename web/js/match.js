// Port of engine/banyan/match.py. Keep the two in step: web/tests/parity.test.mjs compares them.
import { PLACEHOLDER, SPACE, template } from "./clean.js";
import { classify } from "./categories.js";
import { jaccard, shingles } from "./similarity.js";

export const MAX_CHARS = 2000;
const MIN_WORDS = 4;
const MATCH_AT = 0.35;
const VERY_LIKELY_AT = 0.6;
const MAX_SHOWN = 0.99;
const PLACEHOLDER_RE = new RegExp(PLACEHOLDER, "g");
const LINE_BREAK = new RegExp("\\r\\n|[\\n\\r\\v\\f\\x1c-\\x1e\\x85\\u2028\\u2029]", "u");

const result = (status, tpl, best = null, relatives = [], label = null, category = null) => ({
  status, template: tpl, best, relatives, confidence_label: label, category,
});

function categoryOf(tpl, index) {
  if (!index.category_model) return null;
  const [score, id] = classify(tpl, index.category_model);
  return { id, score: Math.min(Math.round(score * 100) / 100, MAX_SHOWN) };
}

const SPACES = new RegExp(`[${SPACE}]+`, "u");
const wordsOutsidePlaceholders = (tpl) => tpl.replace(PLACEHOLDER_RE, " ").split(SPACES).filter(Boolean).length;
// Shingles of each index template, computed once per loaded index.
const indexShingles = new WeakMap();
const lastChars = (text) => Array.from(text).slice(-MAX_CHARS).join("");

function ranked(tpl, index) {
  if (!indexShingles.has(index)) {
    indexShingles.set(index, Object.entries(index.versions).map(([vid, v]) => [vid, shingles(v.template)]));
  }
  const sets = shingles(tpl);
  return indexShingles.get(index)
    .map(([vid, set]) => [jaccard(sets, set), vid])
    .sort((a, b) => b[0] - a[0] || (a[1] < b[1] ? -1 : a[1] > b[1] ? 1 : 0));
}

export function candidates(text) {
  text = lastChars(text);
  const raw = [...new Set([text, ...text.split(LINE_BREAK)])];
  return [...new Set(raw.map(template))].filter((p) => wordsOutsidePlaceholders(p) >= MIN_WORDS);
}

export function check(text, index) {
  if (!text.trim()) return result("no_text", "");
  const pieces = candidates(text);
  if (!pieces.length) return result("too_short", template(lastChars(text)));

  let tpl = null;
  let scored = [];
  for (const piece of pieces) {
    const s = ranked(piece, index);
    if (tpl === null || (s[0]?.[0] ?? 0) > (scored[0]?.[0] ?? 0)) [tpl, scored] = [piece, s];
  }
  const relatives = scored.slice(0, 4).map(([sim, vid]) => ({
    version: vid,
    family: index.versions[vid].family,
    similarity: Math.min(Math.round(sim * 100) / 100, MAX_SHOWN),
  }));
  const category = categoryOf(tpl, index);
  if (!scored.length || scored[0][0] < MATCH_AT) return result("no_family", tpl, null, relatives, "not sure", category);
  const [bestSim, best] = scored[0];
  const label = bestSim >= VERY_LIKELY_AT ? "very likely a scam" : "likely a scam";
  return result("match", tpl, best, relatives, label, category);
}
