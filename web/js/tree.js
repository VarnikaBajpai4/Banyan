// Draws one scam family as a cute tree: the first version is the trunk, each version a fruit.
const INK = "#2b2b3a";
const BARK = "#c98f62";
const DEAD = "#e2d3c2";
const LEAF = "#7cc66b";
const CORAL = "#ff6b5b";
const SLOT = 76;
const LEVEL = 92;
const PAD = 46;
const TOP = 70;
const BOTTOM = 112;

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

function pill(x, y, label, fill, color, width) {
  return `<g transform="translate(${x} ${y})"><rect x="${-width / 2}" y="-13" width="${width}" height="26" rx="13" fill="${fill}" stroke="${INK}" stroke-width="1.6"/><text y="5" text-anchor="middle" font-size="13.5" font-weight="700" fill="${color}">${escape(label)}</text></g>`;
}

export function drawTree(svg, index, familyId, highlightId, selectedId, lang, text, interactive = true) {
  const family = index.families.find((f) => f.id === familyId);
  const versions = index.versions;
  const { root, pos, reach, slots, maxDepth } = layout(family.versions, versions);
  const width = Math.max(340, PAD * 2 + (slots - 1) * SLOT);
  const height = TOP + maxDepth * LEVEL + BOTTOM;
  const offset = (width - (PAD * 2 + (slots - 1) * SLOT)) / 2;
  const xy = (id) => [PAD + offset + pos.get(id).slot * SLOT, height - BOTTOM - pos.get(id).depth * LEVEL + 20];

  const lineage = new Set();
  for (let id = highlightId; id; id = versions[id].parent) lineage.add(id);

  const [rx, ry] = xy(root);
  const ground = height - 34;
  const parts = [
    `<rect width="${width}" height="${height}" fill="url(#sky)"/>`,
    `<path d="M-4 ${ground} Q${width / 2} ${ground - 26} ${width + 4} ${ground} V${height + 4} H-4 Z" fill="#bfe3a6" stroke="${INK}" stroke-width="2.5"/>`,
    `<path d="M${rx - 15} ${ground - 8} C${rx - 9} ${ry + 40} ${rx - 8} ${ry + 20} ${rx - 9} ${ry} L${rx + 9} ${ry} C${rx + 8} ${ry + 20} ${rx + 9} ${ry + 40} ${rx + 15} ${ground - 8} Z" fill="${BARK}" stroke="${INK}" stroke-width="2.5" stroke-linejoin="round"/>`,
  ];

  const branches = [];
  const tags = [];
  const total = reach.get(root);
  for (const id of family.versions) {
    const parent = versions[id].parent;
    if (!parent) continue;
    const [px, py] = xy(parent);
    const [cx, cy] = xy(id);
    const curve = `M${px} ${py} C${px} ${(py + cy) / 2} ${cx} ${(py + cy) / 2 + 10} ${cx} ${cy}`;
    const w = 3 + 9 * Math.sqrt(reach.get(id) / total);
    const colour = versions[id].status === "stopped" ? DEAD : BARK;
    branches.push([curve, w, colour]);
    const change = versions[id].changes[0];
    if (lineage.has(id) && change) {
      const label = change[lang];
      const tagWidth = Array.from(label).length * 7.4 + 20;
      const tx = Math.min(Math.max((px + cx) / 2, tagWidth / 2 + 4), width - tagWidth / 2 - 4);
      tags.push(pill(tx, (py + cy) / 2 + 4, label, "#fff", INK, tagWidth));
    }
  }
  parts.push(...branches.map(([d, w]) => `<path d="${d}" fill="none" stroke="${INK}" stroke-width="${w + 5}" stroke-linecap="round"/>`));
  parts.push(...branches.map(([d, w, c]) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round"/>`));

  const leaves = family.versions
    .filter((id) => versions[id].status !== "stopped" || id === root)
    .map((id) => {
      const [x, y] = xy(id);
      const r = Math.min(9 + 5 * Math.sqrt(versions[id].reports), 24);
      return [[x - r * 0.8, y - r * 0.35, r], [x + r * 0.8, y - r * 0.4, r * 0.92], [x, y - r * 0.95, r * 0.95]];
    })
    .flat();
  parts.push(...leaves.map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${INK}" stroke="${INK}" stroke-width="5"/>`));
  parts.push(...leaves.map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${LEAF}"/>`));
  parts.push(...tags);

  for (const id of family.versions) {
    const v = versions[id];
    const [x, y] = xy(id);
    const [icon, fill] = look(v);
    const mine = id === highlightId;
    const stopped = v.status === "stopped" && !mine;
    const name = v.changes[0]?.[lang] ?? text.startedHere;
    const label = [name, formatDate(v.first_seen, lang), text.reports(v.reports), mine ? text.you : ""].filter(Boolean).join(", ");
    parts.push(
      `<g class="fruit${mine ? " mine" : ""}" data-vid="${id}" ${interactive ? `role="button" tabindex="0" aria-pressed="${id === selectedId}" aria-label="${escape(label)}"` : ""} transform="translate(${x} ${y})">` +
        (mine ? `<circle class="pulse" r="19" fill="none" stroke="${CORAL}" stroke-width="3"/>` : "") +
        `<circle r="19" fill="#fff" stroke="${INK}" stroke-width="${id === selectedId ? 4 : 2.5}"/>` +
        `<circle r="${id === selectedId ? 17 : 17.75}" fill="${mine ? CORAL : fill}" opacity="${stopped ? 0.45 : 1}"/>` +
        `<g fill="none" stroke="${INK}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" opacity="${stopped ? 0.6 : 1}">${ICONS[icon]}</g></g>`,
    );
  }

  if (highlightId) {
    const [hx, hy] = xy(highlightId);
    const w = Array.from(text.you).length * 7.6 + 24;
    const tx = Math.min(Math.max(hx, w / 2 + 4), width - w / 2 - 4);
    parts.push(pill(tx, hy - 42, text.you, CORAL, INK, w));
  }
  const signW = Array.from(text.startedHere).length * 7.6 + 24;
  const sx = Math.min(rx + 22 + signW / 2, width - signW / 2 - 4);
  parts.push(pill(sx, ground - 18, text.startedHere, "#fff5d6", INK, signW));

  svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
  svg.setAttribute("preserveAspectRatio", "xMidYMax meet");
  svg.innerHTML =
    `<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e3f2ff"/><stop offset="1" stop-color="#f8fcff"/></linearGradient></defs>` +
    parts.join("");
}
