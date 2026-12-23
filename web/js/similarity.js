// Port of the parts of engine/banyan/similarity.py that checking needs.
// Array.from counts code points like Python, so an emoji is one character, not two.
export function shingles(text, n = 3) {
  const chars = Array.from(text);
  if (chars.length <= n) return new Set(text ? [text] : []);
  const set = new Set();
  for (let i = 0; i <= chars.length - n; i++) set.add(chars.slice(i, i + n).join(""));
  return set;
}

export function jaccard(a, b) {
  if (!a.size && !b.size) return 0;
  let shared = 0;
  for (const item of a) if (b.has(item)) shared++;
  return shared / (a.size + b.size - shared);
}

// Python's re \w over these texts: letters, numbers, underscore, plus the whole Devanagari block.
const WORD = /\[[a-z:]+\]|[\p{L}\p{N}_ऀ-ॿ]+/gu;
const DIGIT = /\p{Nd}/u;
const STOP = new Set(
  ("a an the and or to of in on for from at is are be will was your you we our us i am it its " +
    "this that with by now ho do ka ki ke ko pe hai").split(" "),
);

export function letterGroups(text, n = 4) {
  const kept = (text.match(WORD) ?? []).filter(
    (w) => Array.from(w).length >= 3 && !STOP.has(w) && !w.startsWith("[") && !DIGIT.test(w),
  );
  const chars = Array.from(kept.join(" "));
  const groups = [];
  for (let i = 0; i <= chars.length - n; i++) groups.push(chars.slice(i, i + n).join(""));
  return groups;
}

export function weigh(doc, idf, unseen) {
  const counts = new Map();
  for (const g of doc) counts.set(g, (counts.get(g) ?? 0) + 1);
  const weights = new Map();
  for (const [g, c] of counts) weights.set(g, (1 + Math.log(c)) * (idf[g] ?? unseen));
  const norm = Math.sqrt([...weights.values()].reduce((sum, w) => sum + w * w, 0)) || 1;
  for (const [g, w] of weights) weights.set(g, w / norm);
  return weights;
}

export function cosine(vector, centroid) {
  let sum = 0;
  for (const [g, w] of vector) sum += w * (centroid[g] ?? 0);
  return sum;
}

// Port of verdict.features: content words, each once, sorted so the sum runs in the same order.
export function contentWords(tpl) {
  return [...new Set((tpl.match(WORD) ?? []).filter((w) => !STOP.has(w) && !w.startsWith("[")))].sort();
}
