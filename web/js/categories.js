// Port of classify in engine/banyan/categories.py.
import { cosine, letterGroups, weigh } from "./similarity.js";

export function classify(tpl, model) {
  const vector = weigh(letterGroups(tpl), model.idf, model.unseen);
  const scores = Object.entries(model.centroids).map(([cid, c]) => [cosine(vector, c), cid]);
  scores.sort((a, b) => b[0] - a[0] || (a[1] < b[1] ? -1 : a[1] > b[1] ? 1 : 0));
  return scores[0];
}
