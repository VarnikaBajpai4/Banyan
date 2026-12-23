// Port of engine/banyan/match.py. Keep the two in step: web/tests/parity.test.mjs compares them.
import { PLACEHOLDER, SPACE, template } from "./clean.js";
import { classify } from "./categories.js";
import { contentWords, jaccard, shingles } from "./similarity.js";

export const MAX_CHARS = 2000;
const MIN_WORDS = 4;
const MATCH_AT = 0.25;
const VERY_LIKELY_AT = 0.6;
const CATEGORY_AT = 0.2;
const MAX_SHOWN = 0.99;
const PLACEHOLDER_RE = new RegExp(PLACEHOLDER, "g");
const LINE_BREAK = new RegExp("\\r\\n|[\\n\\r\\v\\f\\x1c-\\x1e\\x85\\u2028\\u2029]", "u");

const result = (status, tpl, best = null, relatives = [], label = null, category = null, words = null) => ({
  status, template: tpl, best, relatives, confidence_label: label, category, words,
});

// Port of verdict.score: above 0, the words fit scams better than normal messages.
const wordScore = (tpl, model) => contentWords(tpl).reduce((sum, w) => sum + (model.weights[w] ?? model.unseen), 0);

function categoryOf(tpl, index) {
  if (!index.category_model) return null;
  const [score, id] = classify(tpl, index.category_model);
  return score >= CATEGORY_AT ? { id, score: Math.min(Math.round(score * 100) / 100, MAX_SHOWN) } : null;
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
  // The verdict model judges the words; the tree places the message. Either one can call it a scam.
  const model = index.verdict_model;
  const raw = model ? wordScore(tpl, model) : null;
  const wordsLikely = model != null && raw > model.likely_above;
  const wordsVery = model != null && raw > model.very_likely_above;
  const words = model ? Math.round(raw * 100) / 100 : null;
  const [bestSim, best] = scored[0] ?? [0, null];
  if (bestSim >= MATCH_AT) {
    const label = bestSim >= VERY_LIKELY_AT || wordsVery ? "very likely a scam" : "likely a scam";
    return result("match", tpl, best, relatives, label, category, words);
  }
  const label = wordsVery ? "very likely a scam" : wordsLikely ? "likely a scam" : "not sure";
  return result("no_family", tpl, null, relatives, label, category, words);
}
