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
