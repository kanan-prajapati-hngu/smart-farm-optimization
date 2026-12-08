const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const context = { window: {}, Intl, fetch: global.fetch };
vm.runInNewContext(fs.readFileSync("static/js/dataset.js", "utf8"), context);
const api = context.window.SmartFarmData;

const csv = fs.readFileSync("static/data/crops.csv", "utf8");
const crops = api.parseCsv(csv);
assert.equal(crops.length, 5, "The dataset must still contain five crops.");
assert.ok(crops.every((crop) => crop.ph_status === "unavailable"), "Sample crops must remain explicitly unverified.");

const verifiedCrop = { ph_min: 6, ph_max: 7, ph_status: "verified", ph_source: "Test reference" };
assert.equal(api.evaluatePhSuitability(verifiedCrop, 6.5).status, "suitable");
assert.equal(api.evaluatePhSuitability(verifiedCrop, 6).status, "suitable", "Range boundaries are inclusive.");
assert.equal(api.evaluatePhSuitability(verifiedCrop, 7).status, "suitable", "Range boundaries are inclusive.");
assert.equal(api.evaluatePhSuitability(verifiedCrop, 5.9).status, "unsuitable");
assert.equal(api.evaluatePhSuitability(verifiedCrop, 7.1).status, "unsuitable");
assert.equal(api.evaluatePhSuitability({ ph_status: "unavailable" }, 6.5).status, "unknown");
assert.equal(api.evaluatePhSuitability({ ph_status: "provisional" }, 6.5).status, "unknown");
assert.equal(api.evaluatePhSuitability(verifiedCrop, null).status, "unknown");
assert.equal(api.evaluatePhSuitability(verifiedCrop, "not-a-number").status, "unknown");

console.log("PASS: CSV structure, five-crop count, and all pH suitability states.");
