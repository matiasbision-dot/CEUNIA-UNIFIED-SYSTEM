# CEUNIA Ω19 — Relational emergence and NEOGÉNESIS

## Purpose
Ω19 extends the Singular AI work into the Red de Singularidades and Club Social.albedrío Ω by detecting candidate collective-capability patterns from explicitly consented collaboration records.

## Operational definition
A NEOGÉNESIS candidate is an exploratory signal that a recurring group interaction may have produced a shared artifact or demonstrated collective capability across multiple contexts. It is not a declaration that a new social identity, friendship, affinity, or subjective group experience exists.

## Evidence requirements
- Explicit consent from every participant for each recorded event.
- At least two distinct participants.
- Timestamp with timezone, context identifier, evidence reference, and observed provenance.
- Supported outcomes are shared artifact or demonstrated capability.
- Simulated/contrafactual events are not accepted as observed evidence.

## Detection
Events are grouped by the exact participant set. Default exploratory threshold: at least 3 events, 2 distinct contexts, and 3 supported outcomes. Meeting the threshold emits NEOGENESIS_CANDIDATE_REQUIRES_HUMAN_REVIEW only.

## Privacy and fairness
- The output exposes a truncated hash of the participant set, not participant identifiers.
- No popularity, social-worth, intimacy, friendship, or personality inference.
- No global ranking of participants or groups.
- Consent withdrawal, retention, deletion, and access control must be implemented by the integrating application before real deployment.

## Governance
A candidate signal does not change status, reputation, access, permissions, autonomy, or resource allocation. Participants and an authorized human reviewer must validate context, benefit, harms, and whether the group wishes to recognize or retain the result. Any policy change must pass CEUNIA's Punto Albedrío and separate authorization.

## Limitations
- In-memory ledger only; no persistence, encryption, network synchronization, or secure identity.
- Group key is a pseudonymous hash, not anonymization; small groups may be re-identifiable.
- Exact participant-set grouping misses evolving teams and partial overlaps.
- Thresholds are engineering defaults, not empirically calibrated.
- Repeated co-occurrence does not prove causality or emergence.
- No production integration with Ω18, Club Social.albedrío, or the network.

## Validation roadmap
Test privacy and consent withdrawal; evaluate partial-overlap group detection; use participant-approved outcomes; assess false candidate rates, missed patterns, context transfer, and reviewer agreement. Keep observed and simulated evidence separate.


## Estado y límites
Prototipo local de ledger relacional. Los identificadores de participantes deben ser opacos y seudónimos; no usar nombres, correos ni datos personales. El evento exportado conserva esos identificadores, por lo que la carpeta y el hash de grupo no proporcionan anonimización ni control de acceso. Cada participante debe consentir explícitamente. Los candidatos requieren recurrencia en contextos distintos y quedan sujetos a revisión humana. No infiere amistad, afecto, identidad, valor social ni experiencia subjetiva; no ejecuta acciones y no dispone de revocación de consentimiento ni almacenamiento cifrado.


## Partial overlap and temporal correspondence (Ω19.1)

`detect_partial_overlap_candidates(events)` emits pairwise exploratory signals when two observed events:
- share at least one participant but do not have identical participant sets;
- fall within the configured maximum elapsed-time window (default: 30 days);
- retain explicit event-level consent and observed provenance validation.

The signal exposes opaque event references, participant counts, shared-count, Jaccard overlap, context count, and elapsed seconds. It never emits participant identifiers. It does not cluster events transitively, merge participant sets, resolve identities, infer causality, or declare a collective capability. The existing exact-set detector remains unchanged.

Time comparisons normalize timezone-aware timestamps to UTC. The time window is an engineering parameter, not a scientifically calibrated threshold. Consent is validated as recorded on each event; this prototype does not yet re-check a live consent registry at query time or apply a retention/deletion policy to derived signals.

## Ω19.1 maturity

Implemented in code and covered by automated tests in the PR. It remains an in-memory exploratory detector. Production use still requires durable storage, concurrency control, access control, encryption, consent-registry integration, retention rules, and independent security review.
