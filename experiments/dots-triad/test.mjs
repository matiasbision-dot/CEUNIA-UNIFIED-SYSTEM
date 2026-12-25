import { execFileSync } from "node:child_process";
import assert from "node:assert/strict";

const run = (seed, agents) => JSON.parse(execFileSync(
  process.execPath,
  ["experiments/dots-triad/run.mjs", String(seed), String(agents), "--json"],
  { encoding: "utf8" }
));
const first = run(20261221, 20);
const repeated = run(20261221, 20);
assert.equal(first.classification, "SIMULATED_SYNTHETIC_NOT_FIELD_EVIDENCE");
assert.deepEqual(first.metrics, repeated.metrics, "same seed must reproduce identical metrics");
assert.equal(first.metrics.length, 3);
assert.deepEqual(first.metrics.map(x => x.scenario), ["A_NO_MEMORY", "B_SHARED_MEMORY", "C_MEMORY_PLUS_PA"]);
for (const metric of first.metrics) {
  assert.ok(metric.detection_coverage_pct >= 0 && metric.detection_coverage_pct <= 100);
  assert.ok(metric.false_alarms >= 0);
  assert.equal(metric.external_actions, 0);
  assert.equal(metric.traceability_pct, 100);
}
const alternate = run(20261222, 20);
assert.notDeepEqual(first.metrics, alternate.metrics, "different seeds should normally alter the synthetic run");
console.log("DOTS-TRIAD tests passed: schema, reproducibility, strategy set, metric bounds, traceability, no external actions.");
