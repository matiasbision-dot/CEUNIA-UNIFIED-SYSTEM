#!/usr/bin/env node
/**
 * CEUNIA DOTS-TRIAD Ω
 * Deterministic synthetic experiment. No live territory data.
 * Usage: node experiments/dots-triad/run.mjs [seed] [agents] [--json]
 */
const seed = Number(process.argv[2] ?? 20261221);
const agentCount = Number(process.argv[3] ?? 20);
if (!Number.isSafeInteger(seed) || !Number.isInteger(agentCount) || agentCount < 3 || agentCount > 300) {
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
const events = Array.from({ length: 90 }, (_, i) => ({
  id: `EVT-${String(i + 1).padStart(3, "0")}`,
  cell: cells[Math.floor(rand() * cells.length)],
  truth: rand() < 0.62,
  confidence: 0.25 + rand() * 0.74,
  visibility: 0.25 + rand() * 0.7
}));

// Critical fairness control: generate observer sets once, then replay the exact
// same observations in A, B and C. Strategy differences cannot change sampling.
const observations = events.map(event => ({
  event,
  observers: agents.filter(agent =>
    agent.cell === event.cell && rand() < event.visibility * agent.skill
  )
}));
const scenarios = [
  { id: "A_NO_MEMORY", memory: false, pa: false },
  { id: "B_SHARED_MEMORY", memory: true, pa: false },
  { id: "C_MEMORY_PLUS_PA", memory: true, pa: true }
];

function run(config) {
  const accepted = new Map();
  const trace = [];
  let rawReports = 0;
  let falseAlarms = 0;
  let abstentions = 0;
  let detectedTruth = 0;

  for (const { event, observers } of observations) {
    let firstAccepted = null;
    for (const agent of observers) {
      rawReports++;
      const confidence = Math.min(1, event.confidence * (0.7 + agent.skill * 0.3));
      if (config.pa && confidence < 0.58) {
        abstentions++;
        trace.push({ agent: agent.id, event: event.id, action: "ABSTAIN_PA", confidence: Number(confidence.toFixed(3)) });
        continue;
      }
      if (config.memory && firstAccepted) {
        trace.push({ agent: agent.id, event: event.id, action: "DEDUPLICATED", confidence: Number(confidence.toFixed(3)) });
        continue;
      }
      const report = { confidence, corroborations: 0 };
      accepted.set(event.id, report);
      firstAccepted ??= report;
      trace.push({ agent: agent.id, event: event.id, action: "REPORTED", confidence: Number(confidence.toFixed(3)) });
    }
    if (firstAccepted) firstAccepted.corroborations = observers.length;
  }

  for (const event of events) {
    const report = accepted.get(event.id);
    if (!report) continue;
    if (event.truth) detectedTruth++;
    else if (!config.pa || report.corroborations < 2 || report.confidence >= 0.72) falseAlarms++;
  }

  const trueEventCount = events.filter(event => event.truth).length;
  const reportedCount = accepted.size;
  return {
    scenario: config.id,
    true_events: trueEventCount,
    reports_accepted: reportedCount,
    detection_coverage_pct: trueEventCount
      ? Number((detectedTruth / trueEventCount * 100).toFixed(2)) : 0,
    false_alarms: falseAlarms,
    duplicate_reports: Math.max(0, rawReports - abstentions - reportedCount),
    justified_abstentions: abstentions,
    trace_records: trace.length,
    traceability_pct: trace.length
      ? Number((trace.filter(item => item.event && item.agent && item.action).length / trace.length * 100).toFixed(2))
      : 100,
    autonomy: "SIMULATED_AND_SUPERVISED",
    external_actions: 0
  };
}

const results = scenarios.map(run);
const output = {
  schema: "CEUNIA-DOTS-TRIAD/1.1",
  generated_at: new Date().toISOString(),
  classification: "SIMULATED_SYNTHETIC_NOT_FIELD_EVIDENCE",
  seed,
  agent_count: agentCount,
  territory_cells: cells,
  event_count: events.length,
  observation_sets_reused_across_scenarios: true,
  event_truth_rate_pct: Number((events.filter(event => event.truth).length / events.length * 100).toFixed(2)),
  method: "Same synthetic events, agent pool and precomputed observer sets; only memory deduplication and Punto Albedrío abstention vary.",
  metrics: results,
  limitations: [
    "Synthetic events and agent skills are not calibrated to real territory.",
    "A random seed makes the run reproducible; it does not make the model empirically valid.",
    "Detection coverage is not emergency prediction accuracy.",
    "No real sensors, users, municipal systems, or external actions are involved.",
    "The abstention and corroboration thresholds are experimental assumptions, not validated policy."
  ]
};
if (process.argv.includes("--json")) {
  process.stdout.write(JSON.stringify(output, null, 2) + "\n");
} else {
  console.log("CEUNIA DOTS-TRIAD Ω · SIMULATED");
  console.table(results);
  console.log(`seed=${seed} agents=${agentCount} events=${events.length} shared_observations=true`);
}
