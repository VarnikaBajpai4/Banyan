// Draws scam families as cute trees: the first version is the trunk, each version a fruit.
const INK = "#2b2b3a";
const BARK = "#c98f62";
const DEAD = "#e2d3c2";
const LEAF = "#7cc66b";
const CORAL = "#ff6b5b";
const SLOT = 76;
const LEVEL = 92;
const PAD = 46;
const TOP = 70;
const TRUNK = 84;

const ICONS = {
  bank: '<path d="M-6 -2 L0 -6.5 L6 -2 Z" fill="#2b2b3a"/><path d="M-4.5 -1 V4 M-1.5 -1 V4 M1.5 -1 V4 M4.5 -1 V4 M-6.5 5.5 H6.5"/>',
  card: '<rect x="-7" y="-5" width="14" height="10" rx="2"/><circle cx="-3" cy="-0.5" r="1.8" fill="#2b2b3a"/><path d="M1 -1.5 H4.5 M1 1.8 H3.5"/>',
  finger: '<path d="M-5 3.5 C-6 -3.5 -2 -7 0.5 -7 C4.5 -7 6 -3.5 5.5 1 M-2.5 5.5 C-3.5 0 -2 -4 0.5 -4 C3 -4 3.5 -1 3.5 2 M0 6.5 C-1 3 -1 -1 0.6 -1 C1.4 -1 1.2 2.5 1.4 4"/>',
  box: '<path d="M-7 -3 L0 -6.5 L7 -3 V4.5 L0 8 L-7 4.5 Z M-7 -3 L0 0.5 L7 -3 M0 0.5 V8"/>',
  bolt: '<path d="M1.5 -7 L-4.5 1 H0 L-1.5 7 L4.5 -1 H0 Z" fill="#2b2b3a" stroke="none"/>',
  coin: '<circle r="6.5"/><path d="M-2 -2.5 H2.5 M-2 0 H2.5 M0 -2.5 C3 -2.5 3 2 0 2 L-2 2 L2.5 5"/>',
  plane: '<path d="M-6.5 -0.5 L6.5 -6 L3.5 6 L0 2 Z M0 2 L6.5 -6"/>',
  play: '<rect x="-7" y="-5" width="14" height="10" rx="3"/><path d="M-1.5 -2.5 L2.5 0 L-1.5 2.5 Z" fill="#2b2b3a"/>',
  pin: '<path d="M0 7 C-5 1 -5.5 -1 -5.5 -2.5 A5.5 5.5 0 0 1 5.5 -2.5 C5.5 -1 5 1 0 7 Z"/><circle cy="-2.5" r="1.8" fill="#2b2b3a"/>',
  star: '<path d="M0 -6.5 L1.9 -2 L6.5 -1.6 L3 1.5 L4 6 L0 3.6 L-4 6 L-3 1.5 L-6.5 -1.6 L-1.9 -2 Z"/>',
  bag: '<path d="M-5.5 -2 H5.5 L4.5 6.5 H-4.5 Z M-2.5 -2 V-4 A2.5 2.5 0 0 1 2.5 -4 V-2"/>',
  case: '<rect x="-6.5" y="-3" width="13" height="9" rx="1.5"/><path d="M-2.5 -3 V-5 H2.5 V-3 M-6.5 1 H6.5"/>',
  hindi: '<text y="5" text-anchor="middle" font-size="14" font-weight="800" fill="#2b2b3a" stroke="none">अ</text>',
};

// Who the version pretends to be decides its icon and colour. First match wins.
const LOOKS = [
  [/\bparcel\b|\bcourier\b/, "box", "#ffb38a"],
  [/\baadhaar\b/, "finger", "#a6e8c8"],
  [/\bpan\b/, "card", "#ffd36b"],
  [/\bbank\b|\bkyc\b/, "bank", "#ffd36b"],
  [/\belectricity\b|\bbijli\b/, "bolt", "#9fd8ff"],
  [/\busdt\b|\bcrypto\b/, "coin", "#ffe08a"],
  [/telegram/, "plane", "#9fd8ff"],
  [/youtube/, "play", "#ffb3b3"],
  [/google maps|hotel/, "pin", "#a6e8c8"],
  [/\bmovies?\b/, "star", "#c6b8ff"],
  [/\bamazon\b/, "bag", "#ffb38a"],
];

export const escape = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
export const formatDate = (iso, lang) =>
  new Date(iso).toLocaleDateString(lang === "hi" ? "hi-IN" : "en-IN", { month: "short", year: "numeric" });

function look(version) {
  if (version.language === "hindi") return ["hindi", "#c6b8ff"];
  const hit = LOOKS.find(([pattern]) => pattern.test(version.template));
  return hit ? [hit[1], hit[2]] : ["case", "#c6b8ff"];
}

function layout(ids, versions) {
  const children = new Map(ids.map((id) => [id, []]));
  let root = null;
  for (const id of ids) {
    const parent = versions[id].parent;
    if (parent) children.get(parent).push(id);
    else root = id;
  }
  const pos = new Map();
  const reach = new Map();
  let slot = 0;
  let maxDepth = 0;
  (function place(id, depth) {
    maxDepth = Math.max(maxDepth, depth);
    const kids = children.get(id);
    kids.forEach((kid) => place(kid, depth + 1));
    const x = kids.length ? kids.reduce((sum, kid) => sum + pos.get(kid).slot, 0) / kids.length : slot++;
    pos.set(id, { slot: x, depth });
    reach.set(id, versions[id].reports + kids.reduce((sum, kid) => sum + reach.get(kid), 0));
  })(root, 0);
  return { root, pos, reach, slots: slot, maxDepth };
}

const textWidth = (label, perChar = 7.4) => Array.from(label).length * perChar + 24;

function pill(x, y, label, fill, color, width) {
  return `<g transform="translate(${x} ${y})"><rect x="${-width / 2}" y="-13" width="${width}" height="26" rx="13" fill="${fill}" stroke="${INK}" stroke-width="1.8"/><text y="5" text-anchor="middle" font-size="13.5" font-weight="700" fill="${color}">${escape(label)}</text></g>`;
}

// A family as SVG markup with its trunk base at y = height, so a scene can plant it on a hill.
export function treeMarkup(index, familyId, { highlightId = null, selectedId = null, lang, text, interactive = true, sign = null, minWidth = 300, keep = null }) {
  const family = index.families.find((f) => f.id === familyId);
  const versions = index.versions;
  // keep draws only part of the family: a set of versions that includes every ancestor of its members.
  const ids = keep ? family.versions.filter((id) => keep.has(id)) : family.versions;
  const { root, pos, reach, slots, maxDepth } = layout(ids, versions);
  const width = Math.max(minWidth, PAD * 2 + (slots - 1) * SLOT);
  const height = TOP + maxDepth * LEVEL + TRUNK;
  const offset = (width - (PAD * 2 + (slots - 1) * SLOT)) / 2;
  const xy = (id) => [PAD + offset + pos.get(id).slot * SLOT, height - TRUNK - pos.get(id).depth * LEVEL];

  const lineage = new Set();
  for (let id = highlightId; id; id = versions[id].parent) lineage.add(id);

  const [rx, ry] = xy(root);
  const parts = [
    `<path d="M${rx - 17} ${height + 10} C${rx - 9} ${ry + 46} ${rx - 8} ${ry + 20} ${rx - 9} ${ry} L${rx + 9} ${ry} C${rx + 8} ${ry + 20} ${rx + 9} ${ry + 46} ${rx + 17} ${height + 10} Z" fill="${BARK}" stroke="${INK}" stroke-width="2.5" stroke-linejoin="round"/>`,
    `<path d="M${rx - 3} ${ry + 30} q2 8 0 16 M${rx + 4} ${ry + 52} q-2 7 0 13" fill="none" stroke="#9a6a45" stroke-width="2" stroke-linecap="round"/>`,
  ];

  const branches = [];
  const tags = [];
  const total = reach.get(root);
  for (const id of ids) {
    const parent = versions[id].parent;
    if (!parent) continue;
    const [px, py] = xy(parent);
    const [cx, cy] = xy(id);
    const curve = `M${px} ${py} C${px} ${(py + cy) / 2} ${cx} ${(py + cy) / 2 + 10} ${cx} ${cy}`;
    const w = 3 + 9 * Math.sqrt(reach.get(id) / total);
    branches.push([curve, w, versions[id].status === "stopped" ? DEAD : BARK]);
    const change = versions[id].changes[0];
    if (lineage.has(id) && change) {
      const label = change[lang];
      const tagWidth = textWidth(label);
      const tx = Math.min(Math.max((px + cx) / 2, tagWidth / 2 + 4), width - tagWidth / 2 - 4);
      tags.push(pill(tx, (py + cy) / 2 + 4, label, "#fff", INK, tagWidth));
    }
  }
  parts.push(...branches.map(([d, w]) => `<path d="${d}" fill="none" stroke="${INK}" stroke-width="${w + 5}" stroke-linecap="round"/>`));
  parts.push(...branches.map(([d, w, c]) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round"/>`));

  const leaves = ids
    .filter((id) => versions[id].status !== "stopped" || id === root)
    .flatMap((id) => {
      const [x, y] = xy(id);
      const r = Math.min(10 + 5 * Math.sqrt(versions[id].reports), 25);
      return [[x - r * 0.85, y - r * 0.3, r], [x + r * 0.85, y - r * 0.38, r * 0.92], [x, y - r * 0.98, r * 0.96]];
    });
  parts.push(...leaves.map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${INK}" stroke="${INK}" stroke-width="5"/>`));
  parts.push(...leaves.map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${LEAF}"/>`));
  parts.push(...leaves.map(([x, y, r]) => `<circle cx="${x - r * 0.3}" cy="${y - r * 0.35}" r="${r * 0.32}" fill="#a3dc8f"/>`));
  parts.push(...tags);

  for (const id of ids) {
    const v = versions[id];
    const [x, y] = xy(id);
    const [icon, fill] = look(v);
    const mine = id === highlightId;
    const stopped = v.status === "stopped" && !mine;
    const name = v.changes[0]?.[lang] ?? text.startedHere;
    const label = [name, formatDate(v.first_seen, lang), text.reports(v.reports), mine ? text.you : ""].filter(Boolean).join(", ");
    const control = interactive ? `role="button" tabindex="0" aria-pressed="${id === selectedId}" aria-label="${escape(label)}"` : "";
    parts.push(
      `<g class="fruit${mine ? " mine" : ""}" data-vid="${id}" ${control} transform="translate(${x} ${y})">` +
        (mine ? `<circle class="pulse" r="20" fill="none" stroke="${CORAL}" stroke-width="3"/>` : "") +
        `<circle r="21.5" fill="#fff"/>` +
        `<circle r="19" fill="#fff" stroke="${INK}" stroke-width="${id === selectedId ? 4 : 2.5}"/>` +
        `<circle r="${id === selectedId ? 17 : 17.75}" fill="${mine ? CORAL : fill}" opacity="${stopped ? 0.45 : 1}"/>` +
        `<g fill="none" stroke="${INK}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" opacity="${stopped ? 0.6 : 1}">${ICONS[icon]}</g></g>`,
    );
  }

  if (highlightId) {
    const [hx, hy] = xy(highlightId);
    const w = textWidth(text.you, 7.6);
    parts.push(pill(Math.min(Math.max(hx, w / 2 + 4), width - w / 2 - 4), hy - 44, text.you, CORAL, INK, w));
  }
  if (sign) {
    const w = textWidth(sign, 7.6);
    parts.push(pill(Math.min(rx + 26 + w / 2, width - w / 2 - 4), height - 22, sign, "#fff5d6", INK, w));
  }
  return { markup: parts.join(""), width, height };
}

export function drawTree(svg, index, familyId, highlightId, selectedId, lang, text, keep = null) {
  const tree = treeMarkup(index, familyId, { highlightId, selectedId, lang, text, sign: text.startedHere, keep });
  svg.setAttribute("viewBox", `0 0 ${tree.width} ${tree.height + 12}`);
  svg.setAttribute("preserveAspectRatio", "xMidYMax meet");
  svg.innerHTML = tree.markup;
}

// Every family planted side by side on one hill, bigger trees for more reports.
// A real family can have dozens of versions. A readable view keeps its most reported versions,
// any versions that must show, and the branches that join them to the trunk.
export function subtree(index, familyId, size, must = []) {
  const versions = index.versions;
  const family = index.families.find((f) => f.id === familyId);
  const top = [...family.versions].sort((a, b) => versions[b].reports - versions[a].reports || (a < b ? -1 : 1)).slice(0, size);
  const keep = new Set();
  for (const id of [...must, ...top]) for (let v = id; v && !keep.has(v); v = versions[v].parent) keep.add(v);
  return keep;
}

const PREVIEW_SIZE = 7;

export function drawGrove(svg, index, families, lang, text) {
  const W = 760;
  const H = 640;
  const ground = H - 70;
  const most = Math.max(...families.map((f) => f.reports));
  const trees = families.map((f) => ({
    f, tree: treeMarkup(index, f.id, { lang, text, interactive: false, minWidth: 150, keep: subtree(index, f.id, PREVIEW_SIZE) }),
  }));
  const tallest = Math.max(...trees.map(({ tree }) => tree.height));
  const base = Math.min(W / trees.reduce((sum, { tree }) => sum + tree.width * 0.78, 0), (ground - 20) / tallest);
  const sized = trees.map(({ f, tree }) => {
    const s = Math.min(base * (0.72 + 0.28 * Math.sqrt(f.reports / most)), (ground - 20) / tree.height);
    return { f, tree, s, w: tree.width * s };
  });
  // Trees share the width; their empty side padding may overlap a little.
  const total = sized.reduce((sum, t) => sum + t.w, 0);
  const squeeze = Math.min(1, W / total);
  let cursor = (W - total * squeeze) / 2;
  const parts = [];
  let lastSign = { right: -Infinity, row: 1 };
  for (const { f, tree, s, w } of sized) {
    const cx = cursor + (w * squeeze) / 2;
    cursor += w * squeeze;
    const label = f.spreading ? `${f.name} ·` : f.name;
    const sw = textWidth(label, 10.2) + (f.spreading ? 22 : 0);
    const sx = Math.min(Math.max(cx, sw / 2 + 4), W - sw / 2 - 4);
    // A sign that would touch its neighbour drops to the second row.
    const row = sx - sw / 2 < lastSign.right + 8 && lastSign.row === 0 ? 1 : 0;
    lastSign = { right: sx + sw / 2, row };
    const sy = ground + 30 + row * 52;
    const control = f.example === undefined ? "" : `data-example="${f.example}" role="button" tabindex="0"`;
    const name = f.spreading ? `${f.name}, ${f.spreading}` : f.name;
    parts.push(
      `<g class="grove-tree" ${control} aria-label="${escape(name)}">` +
        `<g transform="translate(${cx - (tree.width * s) / 2} ${ground - tree.height * s}) scale(${s})">${tree.markup}</g>` +
        `<path d="M${cx} ${ground - 4} V${sy}" stroke="${INK}" stroke-width="2.5"/>` +
        `<g transform="translate(${sx} ${sy})">` +
        `<rect x="${-sw / 2}" y="0" width="${sw}" height="40" rx="13" fill="#fff5d6" stroke="${INK}" stroke-width="2.5"/>` +
        `<text x="${f.spreading ? -9 : 0}" y="27" text-anchor="middle" font-size="19" font-weight="800" fill="${INK}">${escape(f.name)}</text>` +
        (f.spreading ? `<circle cx="${sw / 2 - 18}" cy="20" r="6.5" fill="${CORAL}" stroke="${INK}" stroke-width="1.8"><title>${escape(f.spreading)}</title></circle>` : "") +
        `</g></g>`,
    );
  }
  svg.setAttribute("viewBox", `0 0 ${W} ${H + 96}`);
  svg.setAttribute("preserveAspectRatio", "xMidYMax meet");
  svg.innerHTML = parts.join("");
}
