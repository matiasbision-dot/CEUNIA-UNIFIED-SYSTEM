(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.CEUNIAAudit = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const meaningful = (value) => typeof value === "string"
    && value.trim() !== ""
    && !["no declarada", "sin evidencia", "unknown", "n/a"].includes(value.trim().toLowerCase());

  function summarize(events) {
    const safeEvents = Array.isArray(events) ? events : [];
    const observations = safeEvents.filter((event) => event && event.type === "observation" && event.data && typeof event.data === "object");
    const subjects = observations.map((event) => String(event.data.subject || "").trim().toLocaleLowerCase()).filter(Boolean);
    const uniqueSubjects = new Set(subjects);
    const duplicateSubjects = subjects.length - uniqueSubjects.size;
    const evidenceComplete = observations.filter((event) => meaningful(event.data.evidence)).length;
    const detailComplete = observations.filter((event) => meaningful(event.data.detail)).length;
    const confidenceKnown = observations.filter((event) => ["baja", "media", "alta"].includes(String(event.data.confidence || "").trim().toLowerCase())).length;
    const lowConfidence = observations.filter((event) => String(event.data.confidence || "").trim().toLowerCase() === "baja").length;
    const missingFields = observations.filter((event) =>
      !meaningful(event.data.subject) || !meaningful(event.data.detail) || !meaningful(event.data.evidence)
    ).length;

    const countBy = (field) => {
      const counts = new Map();
      for (const event of observations) {
        const raw = event.data[field];
        const label = meaningful(raw) ? String(raw).trim() : "No declarado";
        counts.set(label, (counts.get(label) || 0) + 1);
      }
      return [...counts.entries()]
        .map(([label, count]) => ({ label, count }))
        .sort((a, b) => b.count - a.count || a.label.localeCompare(b.label));
    };

    return {
      schema: "ceunia.evolution-audit-summary.v1",
      scope: "descriptive_local_observations",
      totalEvents: safeEvents.length,
      observations: observations.length,
      decisions: safeEvents.filter((event) => event && event.type === "punto_albedrio").length,
      uniqueSubjects: uniqueSubjects.size,
      duplicateSubjects,
      evidenceComplete,
      evidenceMissing: observations.length - evidenceComplete,
      detailComplete,
      confidenceKnown,
      confidenceUnknown: observations.length - confidenceKnown,
      lowConfidence,
      missingFields,
      domainBreakdown: countBy("domain"),
      evidenceBreakdown: countBy("evidence"),
      limitations: [
        "Descriptive counts only; no quality score or causal inference.",
        "Local browser data only; not independently verified.",
        "A recorded evidence label does not establish that the underlying claim is true."
      ]
    };
  }

  return { summarize };
});
