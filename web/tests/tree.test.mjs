import assert from "node:assert/strict";
import { test } from "node:test";

import { subtree } from "../js/tree.js";

const v = (parent, reports) => ({ parent, reports });
const index = {
  families: [{ id: "f", versions: ["a", "b", "c", "d", "e"] }],
  versions: { a: v(null, 1), b: v("a", 1), c: v("b", 9), d: v("a", 5), e: v("d", 1) },
};

test("subtree keeps the most reported versions and every ancestor", () => {
  assert.deepEqual([...subtree(index, "f", 1)].sort(), ["a", "b", "c"]);
});

test("subtree always keeps the versions that must show", () => {
  assert.deepEqual([...subtree(index, "f", 1, ["e"])].sort(), ["a", "b", "c", "d", "e"]);
});
