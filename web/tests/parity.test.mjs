import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { template } from "../js/clean.js";
import { check } from "../js/match.js";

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
];

for (const text of CASES) {
  test(`same result as Python: ${text.slice(0, 40)}`, () => {
    const py = pythonCheck(text);
    const js = check(text, index);
    assert.equal(js.status, py.status);
    assert.equal(js.template, py.template);
    assert.equal(js.best, py.best);
    assert.equal(js.confidence_label, py.confidence_label);
    assert.deepEqual(js.relatives.map((r) => r.version), py.relatives.map((r) => r.version));
  });
}

test("cleaning hides personal details and Devanagari digits", () => {
  assert.equal(template("call ९८७६५४३२१० now"), "call [number] now");
  assert.equal(template("open abc.io/xyz123"), "open [link:web]");
});
