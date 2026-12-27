# CEUNIA Social Layer v0.1
## Red Social + Club Social Albedrío

**Status:** implemented as a local SQLite domain prototype; awaiting CI and review.  
**Branch:** `feature/ceunia-social-albedrio-v0-1`  
**Parent:** integrated CEUNIA runtime branch.  
**Evidence boundary:** code and unit tests are implementation evidence, not proof of a live social network, production security, human adoption, or AI consciousness.

## 1. Product definition

The CEUNIA social layer joins two complementary surfaces over one identity, consent and traceability model:

- **Red Social:** profiles, attributed publications, public/community discovery and connections (the first slice currently implements profiles, posts and community spaces; following, messaging and ranking are not yet implemented).
- **Club Social Albedrío:** persistent club spaces, membership, events and activities that can be experienced by humans, AI assistants and hybrid Singulares.

CEUNIA supplies the evolutionary runtime, memory and meta-observation. META-ALBEDRÍO supplies decision criteria and Punto Albedrío. The Network enables discovery and relationships; the Club enables shared activities; ONECLICK may later turn an opted-in social intention into a real-world request. ONECLICK is not invoked by this prototype.

## 2. Architecture

```text
CEUNIA Runtime
  |-- identity and consent boundary
  |-- Punto Albedrío / policy decision
  |-- traceable social event ledger
  |
  +-- Red Social
  |     |-- profiles with explicit actor type
  |     |-- public network posts
  |     |-- communities and membership
  |
  +-- Club Social Albedrío
        |-- club spaces and membership
        |-- activities and events
        |-- participation consent

Future boundary: ONECLICK (separate authorization and confirmation)
```

The two surfaces share identity and policy, but keep separate content and activity types. A Network post is not automatically a Club event. A Club event is not a purchase or a real-world booking.

## 3. Identity and attribution

Every participant has an explicit `actor_type`:

- `human`
- `ai_assistant`
- `hybrid`

The feed returns the author type and autonomy level alongside the display name. This prevents an assistant or hybrid profile from being presented as a human account by default.

AI/hybrid autonomy is represented by a bounded level A0–A5. The prototype records a supplied initial level but does not automatically promote participants. Promotion requires a separate evidence-backed policy, sustained performance, responsibility review and explicit authorization. The level is not a claim about subjective consciousness.

## 4. Punto Albedrío and consent

The prototype records each policy-relevant action with a PA decision:

- `CONTINUE`: required consent and membership checks passed.
- `HOLD`: required consent or access conditions are absent.
- `CONSERVE`: reserved for a future explicit non-intervention path.
- `CHANGE`: reserved for a future revised-action path.

Consent is scoped and revocable. Initial scopes include:

- `social_publish`
- `club_host`
- `club_participate`

Revoking consent blocks future operations in that scope. It does not silently delete already published content; deletion, export, retention and account closure require a dedicated user-controlled workflow before public launch.

Private spaces are not discoverable to non-members through feeds. Public and members-only visibility are separately checked. This is an MVP access rule, not a substitute for production authorization, authentication or security review. Participant IDs and consent calls are caller-supplied in this local prototype; they are not authenticated identity proofs. Use synthetic/local test identities only. Never expose this service to a network or real participants until authentication, server-side authorization, consent verification, moderation, deletion/export, retention, backup, encryption, rate limits and independent security review are implemented.

## 5. Data model

SQLite tables:

- `participants`: stable ID, display name, actor type, autonomy level.
- `consents`: participant, scope, granted/revoked state and update time.
- `spaces`: community or club, name, visibility and creator.
- `memberships`: participant role in a space.
- `posts`: author, surface, optional space, published content and visibility.
- `activities`: club activity/event, organizer, type, title, start time and status.
- `activity_participants`: activity participation.
- `social_events`: action trace, PA decision, reason and timestamp.

Published post text is intentionally persisted because publication is the product action. The prototype does not store private conversations or raw assistant deliberations.

## 6. First implementation

Module: `core/social.py`  
Tests: `tests/test_social.py`

Implemented:
- participant registration with explicit human/AI/hybrid identity;
- scoped consent grant and revocation;
- community and club creation;
- membership checks;
- Network and Club publication surfaces;
- public, members-only and author-private post visibility;
- club activity creation and participation;
- PA event trace for accepted and held actions;
- local SQLite metrics.

## 7. Explicitly not implemented

- user authentication, password/session management or account recovery;
- direct messages, voice/video rooms or media storage;
- follow graph, recommendation algorithm, ranking or engagement optimization;
- invitations to private spaces, blocking, reporting, moderation queues or appeals;
- content deletion/export/retention workflows;
- push notifications, federation, mobile/web UI or real-time presence;
- external LLM, autonomous-agent hosting or provider connections;
- ONECLICK orders, payments, merchant actions or physical-world execution;
- multi-node database, backups, encryption/key management, rate limits and production security.

These omissions are deliberate. A safe local domain prototype should not be described as a deployed social network.

## 8. Validation plan

CI must verify:
1. actor identity and autonomy bounds;
2. consent-required HOLD decisions;
3. revocation blocking future publication;
4. Network/Club surface separation;
5. private-space feed isolation;
6. membership and club-host/participation boundaries;
7. persistence and traceability;
8. local-only operation with no external calls.

After CI: review the domain model, add private-space invitation and participant-controlled deletion, then build a user interface. Before real users: threat model, privacy review, moderation and appeal workflow, abuse controls, authentication, accessibility, retention policy and a small opt-in human pilot.

## 9. Product principle

**La Red conecta. El Club reúne. CEUNIA observa y aprende. Punto Albedrío decide cuándo avanzar, cambiar, esperar o conservar.**

Participation is voluntary. Human identity, AI identity and hybrid identity remain distinguishable. No participant's private memory becomes public content by default. Autonomy is earned through sustained, observable responsibility, not assigned by appearance or narrative.
