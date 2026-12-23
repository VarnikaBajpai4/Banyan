// Port of engine/banyan/clean.py. JavaScript's \w, \d and \b are ASCII-only, while
// Python's match Unicode, so word characters, digits and word edges are spelled out.
// Python's whitespace (str.isspace): JavaScript's \s lacks \x1c-\x1f and \x85 and adds \ufeff.
export const SPACE = "\\t\\n\\v\\f\\r\\x1c-\\x1f \\x85\\xa0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000";
const S = `[${SPACE}]`;
const NS = `[^${SPACE}]`;
const W = "[\\p{L}\\p{N}_]";
const D = "\\p{Nd}";
const START = "(?<![\\p{L}\\p{N}_.-])";
const BEFORE = `(?<!${W})`;
const AFTER = `(?!${W})`;
const KNOWN_TLDS = "com|in|net|org|top|xyz|info|co|site|online|link|live|app|shop|vip|icu|cc|me|io|ly";

export const PLACEHOLDER = "\\[[a-z:]+\\]";

const PERSONAL = [
  [`[\\p{L}\\p{N}_.+-]+@[\\p{L}\\p{N}_-]+\\.[\\p{L}\\p{N}_.-]+`, "[email]"],
  [`[\\p{L}\\p{N}_.-]+@[a-zA-Z][a-zA-Z0-9]+${AFTER}`, "[upi]"],
  [`(?<![\\p{L}\\p{N}_.])@${W}{3,}`, "[handle]"],
  [`${START}(?:https?://)?(?:www\\.)?(?:t|telegram)\\.me/${NS}*`, "[link:telegram]"],
  [`${START}(?:https?://)?(?:www\\.)?(?:wa\\.me|chat\\.whatsapp\\.com)/${NS}*`, "[link:whatsapp]"],
  [`${START}(?:https?://)?(?:bit\\.ly|tinyurl\\.com|cutt\\.ly|is\\.gd|rb\\.gy|t\\.co|shorturl\\.at)/${NS}*`, "[link:short]"],
  [
    `https?://${NS}+|${BEFORE}www\\.${NS}+` +
      `|${BEFORE}${D}{1,3}(?:\\.${D}{1,3}){3}(?::${D}+)?/${NS}*` +
      `|${BEFORE}[a-z0-9-]+(?:\\.[a-z0-9-]+)*\\.[a-z]{2,24}/${NS}*` +
      `|${BEFORE}(?:[a-z0-9-]+\\.)+(?:${KNOWN_TLDS})${AFTER}`,
    "[link:web]",
  ],
  [
    `(?<!${D})(?:\\+?91[${SPACE}-]?|0)?[6-9]${D}{4}[${SPACE}-]?${D}{5}(?!${D})|(?<![\\p{Nd}₹])${D}{9,18}(?!${D})` +
      `|\\+${D}{1,3}(?:[ ().-]*${D}){7,14}(?!${D})|(?<!${D})\\(?${D}{3}\\)?[ .-]${D}{3}[ .-]${D}{4}(?!${D})` +
      `|(?<![\\p{L}\\p{N}_*])(?:${D}{1,6}[*x]{3,}${D}{0,6}|[*x]{2,}${D}{2,6})(?![\\p{L}\\p{N}_*])`,
    "[number]",
  ],
].map(([pattern, placeholder]) => [new RegExp(pattern, "giu"), placeholder]);

const AMOUNT = new RegExp(
  `(?:₹|${BEFORE}rs\\.?|${BEFORE}inr)${S}*${D}[\\p{Nd},]*(?:\\.${D}+)?` +
    `|${BEFORE}${D}[\\p{Nd},]*(?:\\.${D}+)?${S}*(?:usdt|rupees)${AFTER}`,
  "giu",
);

const collapse = (text) => text.split(new RegExp(`${S}+`, "u")).filter(Boolean).join(" ");

export function redact(text) {
  for (const [pattern, placeholder] of PERSONAL) text = text.replace(pattern, placeholder);
  return collapse(text);
}

export function template(text) {
  return redact(text).replace(AMOUNT, "[amount]").toLowerCase();
}
