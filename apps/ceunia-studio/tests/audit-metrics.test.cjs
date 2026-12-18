const test = require("node:test");
const assert = require("node:assert/strict");
const { summarize } = require("../audit-metrics.js");

const observation = (subject, domain, detail, confidence, evidence) => ({
  type: "observation",
  data: { subject, domain, detail, confidence, evidence }
});

test("summarizes counts and domain/evidence distributions", () => {
  const result = summarize([
    observation("A", "Comercio", "Hecho", "alta", "Dato importado"),
    observation("B", "Operaciones", "Otro hecho", "media", "Observación directa"),
    { type: "punto_albedrio", data: {} }
  ]);
  assert.equal(result.totalEvents, 3);
  assert.equal(result.observations, 2);
  assert.equal(result.decisions, 1);
  assert.equal(result.evidenceComplete, 2);
  assert.deepEqual(result.domainBreakdown.map(x => x.label), ["Comercio", "Operaciones"]);
});

test("flags missing fields, unknown confidence and low confidence", () => {
  const result = summarize([
    observation("A", "Comercio", "", "baja", ""),
    observation("B", "Comercio", "Detalle", "no declarada", "Hipótesis")
  ]);
  assert.equal(result.missingFields, 1);
  assert.equal(result.evidenceMissing, 1);
  assert.equal(result.confidenceUnknown, 1);
  assert.equal(result.lowConfidence, 1);
});

test("counts duplicate subjects without deleting or merging records", () => {
  const result = summarize([
    observation("Pedido 1", "Comercio", "x", "media", "Simulación"),
    observation(" pedido 1 ", "Comercio", "y", "alta", "Simulación"),
    observation("Pedido 2", "Comercio", "z", "alta", "Simulación")
  ]);
  assert.equal(result.uniqueSubjects, 2);
  assert.equal(result.duplicateSubjects, 1);
  assert.equal(result.observations, 3);
});

test("handles empty and malformed input safely", () => {
  const empty = summarize(null);
  assert.equal(empty.totalEvents, 0);
  assert.equal(empty.observations, 0);
  assert.deepEqual(empty.domainBreakdown, []);
});

test("does not promote labels into truth or quality claims", () => {
  const result = summarize([observation("A", "Investigación", "Hipótesis", "alta", "Testimonio")]);
  assert.equal(result.scope, "descriptive_local_observations");
  assert.ok(result.limitations.some(x => x.includes("does not establish")));
});
