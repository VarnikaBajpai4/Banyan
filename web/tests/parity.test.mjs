import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { template } from "../js/clean.js";
import { check } from "../js/match.js";
import { letterGroups } from "../js/similarity.js";

const root = fileURLToPath(new URL("../..", import.meta.url));
const engine = join(root, "engine");
const python = process.env.BANYAN_PYTHON ?? join(root, ".venv/bin/python");
const indexPath = join(mkdtempSync(join(tmpdir(), "banyan-")), "index.json");
execFileSync(python, ["-m", "banyan", "build", join(root, "data/example/messages.jsonl"), indexPath], { cwd: engine });
const index = JSON.parse(readFileSync(indexPath, "utf8"));
const pythonCheck = (text) =>
  JSON.parse(execFileSync(python, ["-m", "banyan", "check", indexPath, text], { cwd: engine, encoding: "utf8" }));

const CASES = [
  "Dear customer, your bank KYC expires today. Update now or your account will be blocked: bit.ly/kyc-z",
  "Your parcel is on hold. PAN KYC is pending. Pay ₹25 today to release it: prcl-kyc.top/pay",
  "Dear consumer, your electricity power will be disconnected tonight at 9.30 pm. Call +91 98765 43210",
  "Hello, I am Meera from Talent HR. Simple part-time job: rate restaurants on Google Maps and earn ₹40 per review.",
  "VIP task: pay 70 USDT and get 90 USDT back. Contact t.me/vip_new or raj@okaxis",
  "प्रिय ग्राहक, आपका PAN कार्ड आज ब्लॉक हो जाएगा। अभी KYC अपडेट करें: bit.ly/pan-x",
  "कॉल करें ९८७६५४३२१० अभी, पैसे ₹५०० भेजें sbi-kyc.shop/a1",
  "Your OTP for login is 482910. Do not share it with anyone.",
  "bit.ly/abc123",
  "   ",
  "Mom: did you eat?\n".repeat(150) + "Dear customer, your bank KYC expires today. Update now: bit.ly/x",
  "Dear customer,\u0085your bank KYC\u001fexpires today. Update now: bit.ly/x",
  "Win big 🎉🎉 today!! Visit 192.168.1.1/login and pay Rs. 1,00,000 to a/c 123456789012 🙏",
  "Text +44 7700 900123 or call (555) 123-4567, or 555.123.4567, before 2025-11-15. Pay Rs 2,000 from a/c XX116, Aadhaar ***4206. Dear 70813XXXXX, ask @vip_help. Card 4477XXXXXXXX8006, 977***70.",
];

for (const text of CASES) {
  test(`same result as Python: ${text.slice(0, 40)}`, () => {
    const py = pythonCheck(text);
    const js = check(text, index);
    assert.equal(js.status, py.status);
    assert.equal(js.template, py.template);
    assert.equal(js.best, py.best);
    assert.equal(js.confidence_label, py.confidence_label);
    assert.deepEqual(js.category, py.category);
    assert.equal(js.words, py.words);
    assert.deepEqual(js.relatives.map((r) => r.version), py.relatives.map((r) => r.version));
  });
}

test("letter groups match Python on mixed scripts, digits and emoji", () => {
  const text = "आपका PAN कार्ड ब्लॉक, rs500 २०२५ part-time job 🎉 [link:web] the jobs";
  const py = JSON.parse(execFileSync(python, ["-c",
    "import json,sys; from banyan.similarity import letter_groups; print(json.dumps(letter_groups(sys.argv[1])))", text,
  ], { cwd: engine, encoding: "utf8" }));
  assert.deepEqual(letterGroups(text), py);
});

test("cleaning hides personal details and Devanagari digits", () => {
  assert.equal(template("call ९८७६५४३२१० now"), "call [number] now");
  assert.equal(template("open abc.io/xyz123"), "open [link:web]");
});
