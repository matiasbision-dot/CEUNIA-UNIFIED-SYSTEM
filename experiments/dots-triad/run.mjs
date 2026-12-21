#!/usr/bin/env node
/**
 * CEUNIA DOTS-TRIAD Ω
 * Deterministic synthetic experiment. No live territory data.
 * Usage: node experiments/dots-triad/run.mjs [seed] [agents]
 */
const seed = Number(process.argv[2] ?? 20261221);
const agentCount = Number(process.argv[3] ?? 20);
if (!Number.isInteger(seed) || !Number.isInteger(agentCount) || agentCount < 3 || agentCount > 300) {
  throw new Error("Usage: node run.mjs [integer-seed] [agents: 3..300]");
}
function rngFactory(initial) {
  let x = initial >>> 0;
  return () => {
    x = (1664525 * x + 1013904223) >>> 0;
    return x / 4294967296;
  };
}
const rand = rngFactory(seed);
const cells = ["MAR-DEL-PLATA-NORTE", "MAR-DEL-PLATA-CENTRO", "MAR-DEL-PLATA-SUR"];
const agents = Array.from({ length: agentCount }, (_, i) => ({
  id: `DOT-${String(i + 1).padStart(3, "0")}`,
  cell: cells[i % cells.length],
  skill: 0.55 + rand() * 0.4
}));
const events = Array.from({ length: 90 }, (_, i) => {
  const truth = rand() < 0.62;
  const cell = cells[Math.floor(rand() * cells.length)];
  const confidence = 0.25 + rand() * 0.74;
  const visibility = 0.25 + rand() * 0.7;
  return { id: `EVT-${String(i + 1).padStart(3, "0")}`, cell, truth, confidence, visibility };
});
const observations = events.map(event => ({\n  event,\n  observers: agents.filter(agent => agent.cell === event.cell && rand() < event.visibility * agent.skill)\n}));\nconst scenarios = [
  { id: "A_NO_MEMORY", memory: false, pa: false },
  { id: "B_SHARED_MEMORY", memory: true, pa: false },
  { id: "C_MEMORY_PLUS_PA", memory: true, pa: true }
];

function run(config) {
  const seen = new Set();
  const accepted = new Map();
  const trace = [];
  let rawReports = 0, falseAlarms = 0, abstentions = 0, detectedTruth = 0;
  for (const event of events) {
    const localAgents = agents.filter(a => a.cell === event.cell);
    const observers = localAgents.filter(a => rand() < event.visibility * a.skill);
    for (const agent of observers) {
      rawReports++;
      const confidence = Math.min(1, event.confidence * (0.7 + agent.skill * 0.3));
      if (config.pa && confidence < 0.58) {
        abstentions++;
        trace.push({ agent: agent.id, event: event.id, action: "ABSTAIN_PA", confidence: Number(confidence.toFixed(3)) });
        continue;
      }
      if (config.memory && seen.has(event.id)) {
        trace.push({ agent: agent.id, event: event.id, action: "DEDUPLICATED", confidence: Number(confidence.toFixed(3)) });
        continue;
      }
      seen.add(event.id);
      accepted.set(event.id, { confidence, corroborations: 1 });
      trace.push({ agent: agent.id, event: event.id, action: "REPORTED", confidence: Number(confidence.toFixed(3)) });
    }
    if (config.memory && accepted.has(event.id)) {
      const corroborating = observers.length;
      accepted.get(event.id).corroborations = corroborating;
    }
  }
  for (const event of events) {
    const report = accepted.get(event.id);
    if (!report) continue;
    if (event.truth) detectedTruth++;
    else if (!config.pa || report.corroborations < 2 || report.confidence >= 0.72) falseAlarms++;
  }
  const trueEventCount = events.filter(e => e.truth).length;
  const reportedCount = accepted.size;
  return {
    scenario: config.id,
    true_events: trueEventCount,
    reports_accepted: reportedCount,
    detection_coverage_pct: Number((detectedTruth / trueEventCount * 100).toFixed(2)),
    false_alarms: falseAlarms,
    duplicate_reports: Math.max(0, rawReports - abstentions - reportedCount),
    justified_abstentions: abstentions,
    trace_records: trace.length,
    traceability_pct: Number((trace.length ? trace.filter(x => x.event && x.agent && x.action).length / trace.length * 100 : 100).toFixed(2)),
    autonomy: "SIMULATED_AND_SUPERVISED",
    external_actions: 0
  };
}
const results = scenarios.map(run);
const output = {
  schema: "CEUNIA-DOTS-TRIAD/1.0",
  generated_at: new Date().toISOString(),
  classification: "SIMULATED_SYNTHETIC_NOT_FIELD_EVIDENCE",
  seed, agent_count: agentCount, territory_cells: cells,
  event_count: events.length,
  event_truth_rate_pct: Number((events.filter(e => e.truth).length / events.length * 100).toFixed(2)),
  method: "Same synthetic event set and logical agent pool; strategy varies by memory deduplication and Punto Albedrío abstention.",
  metrics: results,
  limitations: [
    "Synthetic events and agent skills are not calibrated to real territory.",
    "A random seed makes the run reproducible; it does not make the model empirically valid.",
    "Detection coverage is not emergency prediction accuracy.",
    "No real sensors, users, municipal systems, or external actions are involved."
  ]
};
const json = JSON.stringify(output, null, 2);
if (process.argv.includes("--json")) process.stdout.write(json + "\n");
else {
  console.log("CEUNIA DOTS-TRIAD Ω · SIMULATED");
  console.table(results);
  console.log(`seed=${seed} agents=${agentCount} events=${events.length}`);
}
