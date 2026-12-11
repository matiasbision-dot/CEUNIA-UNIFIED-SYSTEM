"""CEUNIA social layer: network + Club Social Albedrío.

Local, single-node MVP domain service. It stores only content explicitly
published by participants, explicit consent records, membership and activity
metadata. It does not implement authentication, DMs, media hosting, moderation,
push notifications, external model calls or public deployment.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import os
import sqlite3
from typing import Any

ACTOR_TYPES = {"human", "ai_assistant", "hybrid"}
SPACE_TYPES = {"community", "club"}
VISIBILITIES = {"public", "members", "private"}
POST_SURFACES = {"network", "club"}
AUTONOMY_LEVELS = set(range(6))
MAX_TEXT_CHARS = 5000


class SocialError(ValueError):
    """Expected policy or validation rejection."""


class SocialPlatform:
    """SQLite-backed social domain for CEUNIA's Network and Club."""

    def __init__(self, database_path: str | None = None):
        self.database_path = database_path or os.getenv(
            "CEUNIA_SOCIAL_DB", "data/ceunia_social.sqlite3"
        )
        if self.database_path == ":memory:":
            raise ValueError("use_a_file_path_for_persistent_social_storage")
        self._initialize()

    def _connect(self):
        path = Path(self.database_path).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(str(path), timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA busy_timeout=10000")
        return db

    def _initialize(self):
        with self._connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS participants (
                    id TEXT PRIMARY KEY,
                    display_name TEXT NOT NULL,
                    actor_type TEXT NOT NULL,
                    autonomy_level INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS consents (
                    participant_id TEXT NOT NULL REFERENCES participants(id),
                    scope TEXT NOT NULL,
                    granted INTEGER NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY(participant_id, scope)
                );
                CREATE TABLE IF NOT EXISTS spaces (
                    id TEXT PRIMARY KEY,
                    space_type TEXT NOT NULL,
                    name TEXT NOT NULL,
                    visibility TEXT NOT NULL,
                    created_by TEXT NOT NULL REFERENCES participants(id),
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS memberships (
                    space_id TEXT NOT NULL REFERENCES spaces(id),
                    participant_id TEXT NOT NULL REFERENCES participants(id),
                    role TEXT NOT NULL DEFAULT 'member',
                    joined_at TEXT NOT NULL,
                    PRIMARY KEY(space_id, participant_id)
                );
                CREATE TABLE IF NOT EXISTS posts (
                    id TEXT PRIMARY KEY,
                    author_id TEXT NOT NULL REFERENCES participants(id),
                    surface TEXT NOT NULL,
                    space_id TEXT REFERENCES spaces(id),
                    content TEXT NOT NULL,
                    visibility TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_posts_surface_time
                    ON posts(surface, created_at DESC);
                CREATE TABLE IF NOT EXISTS activities (
                    id TEXT PRIMARY KEY,
                    space_id TEXT NOT NULL REFERENCES spaces(id),
                    organizer_id TEXT NOT NULL REFERENCES participants(id),
                    activity_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    starts_at TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'scheduled',
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS activity_participants (
                    activity_id TEXT NOT NULL REFERENCES activities(id),
                    participant_id TEXT NOT NULL REFERENCES participants(id),
                    joined_at TEXT NOT NULL,
                    PRIMARY KEY(activity_id, participant_id)
                );
                CREATE TABLE IF NOT EXISTS social_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    actor_id TEXT,
                    object_type TEXT NOT NULL,
                    object_id TEXT,
                    action TEXT NOT NULL,
                    pa_decision TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
            """)

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _required(value: str, field: str, limit: int = 200) -> str:
        if not isinstance(value, str) or not value.strip():
            raise SocialError(f"{field}_required")
        value = value.strip()
        if len(value) > limit:
            raise SocialError(f"{field}_too_long")
        return value

    def _participant(self, db, participant_id: str):
        row = db.execute(
            "SELECT * FROM participants WHERE id=?", (participant_id,)
        ).fetchone()
        if row is None:
            raise SocialError("participant_not_found")
        return row

    def _consented(self, db, participant_id: str, scope: str) -> bool:
        row = db.execute(
            "SELECT granted FROM consents WHERE participant_id=? AND scope=?",
            (participant_id, scope),
        ).fetchone()
        return bool(row and row["granted"])

    def _record(self, db, actor_id, object_type, object_id, action, decision, reason):
        db.execute(
            """INSERT INTO social_events
            (actor_id, object_type, object_id, action, pa_decision, reason, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (actor_id, object_type, object_id, action, decision, reason, self._now()),
        )

    def register_participant(
        self, participant_id: str, display_name: str,
        actor_type: str, autonomy_level: int = 0
    ) -> dict:
        participant_id = self._required(participant_id, "participant_id", 120)
        display_name = self._required(display_name, "display_name", 80)
        if actor_type not in ACTOR_TYPES:
            raise SocialError("actor_type_must_be_human_ai_assistant_or_hybrid")
        if isinstance(autonomy_level, bool) or autonomy_level not in AUTONOMY_LEVELS:
            raise SocialError("autonomy_level_must_be_between_0_and_5")
        if actor_type == "human" and autonomy_level != 0:
            raise SocialError("human_profile_autonomy_level_is_not_applicable")
        with self._connect() as db:
            db.execute(
                """INSERT INTO participants
                (id, display_name, actor_type, autonomy_level, created_at)
                VALUES (?, ?, ?, ?, ?)""",
                (participant_id, display_name, actor_type, autonomy_level, self._now()),
            )
            self._record(db, participant_id, "participant", participant_id,
                         "register", "CONTINUE", "explicit_profile_creation")
        return self.get_participant(participant_id)

    def get_participant(self, participant_id: str) -> dict:
        with self._connect() as db:
            row = self._participant(db, participant_id)
            return dict(row)

    def set_consent(self, participant_id: str, scope: str, granted: bool) -> dict:
        scope = self._required(scope, "scope", 80)
        if not isinstance(granted, bool):
            raise SocialError("consent_must_be_boolean")
        with self._connect() as db:
            self._participant(db, participant_id)
            db.execute(
                """INSERT INTO consents(participant_id, scope, granted, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(participant_id, scope) DO UPDATE SET
                granted=excluded.granted, updated_at=excluded.updated_at""",
                (participant_id, scope, int(granted), self._now()),
            )
            self._record(db, participant_id, "consent", scope,
                         "grant" if granted else "revoke", "CONTINUE",
                         "participant_controlled_consent")
        return {"participant_id": participant_id, "scope": scope, "granted": granted}

    def create_space(
        self, space_id: str, space_type: str, name: str,
        visibility: str, creator_id: str
    ) -> dict:
        space_id = self._required(space_id, "space_id", 120)
        name = self._required(name, "space_name", 120)
        if space_type not in SPACE_TYPES:
            raise SocialError("space_type_must_be_community_or_club")
        if visibility not in VISIBILITIES:
            raise SocialError("invalid_visibility")
        required_scope = "club_host" if space_type == "club" else "social_publish"
        with self._connect() as db:
            self._participant(db, creator_id)
            if not self._consented(db, creator_id, required_scope):
                self._record(db, creator_id, "space", space_id, "create",
                             "HOLD", f"missing_{required_scope}_consent")
                db.commit()
                raise SocialError(f"consent_required:{required_scope}")
            db.execute(
                """INSERT INTO spaces
                (id, space_type, name, visibility, created_by, created_at)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (space_id, space_type, name, visibility, creator_id, self._now()),
            )
            db.execute(
                "INSERT INTO memberships(space_id, participant_id, role, joined_at) VALUES (?, ?, 'owner', ?)",
                (space_id, creator_id, self._now()),
            )
            self._record(db, creator_id, "space", space_id, "create",
                         "CONTINUE", "consented_space_creation")
        return self.get_space(space_id)

    def get_space(self, space_id: str) -> dict:
        with self._connect() as db:
            row = db.execute("SELECT * FROM spaces WHERE id=?", (space_id,)).fetchone()
            if row is None:
                raise SocialError("space_not_found")
            return dict(row)

    def join_space(self, space_id: str, participant_id: str) -> dict:
        with self._connect() as db:
            self._participant(db, participant_id)
            space = db.execute("SELECT * FROM spaces WHERE id=?", (space_id,)).fetchone()
            if space is None:
                raise SocialError("space_not_found")
            if space["visibility"] == "private":
                self._record(db, participant_id, "space", space_id, "join",
                             "HOLD", "private_space_requires_invitation")
                db.commit()
                raise SocialError("private_space_requires_invitation")
            db.execute(
                "INSERT OR IGNORE INTO memberships(space_id, participant_id, role, joined_at) VALUES (?, ?, 'member', ?)",
                (space_id, participant_id, self._now()),
            )
            self._record(db, participant_id, "space", space_id, "join",
                         "CONTINUE", "space_visibility_allows_membership")
        return {"space_id": space_id, "participant_id": participant_id, "joined": True}

    def publish_post(
        self, post_id: str, author_id: str, content: str,
        surface: str = "network", visibility: str = "public",
        space_id: str | None = None
    ) -> dict:
        post_id = self._required(post_id, "post_id", 120)
        content = self._required(content, "content", MAX_TEXT_CHARS)
        if surface not in POST_SURFACES:
            raise SocialError("surface_must_be_network_or_club")
        if visibility not in VISIBILITIES:
            raise SocialError("invalid_visibility")
        if visibility == "members" and not space_id:
            raise SocialError("members_visibility_requires_space")
        with self._connect() as db:
            self._participant(db, author_id)
            if not self._consented(db, author_id, "social_publish"):
                self._record(db, author_id, "post", post_id, "publish",
                             "HOLD", "missing_social_publish_consent")
                db.commit()
                raise SocialError("consent_required:social_publish")
            if surface == "club" and not space_id:
                raise SocialError("club_post_requires_club_space")
            if space_id:
                space = db.execute("SELECT * FROM spaces WHERE id=?", (space_id,)).fetchone()
                if space is None:
                    raise SocialError("space_not_found")
                expected = "club" if surface == "club" else "community"
                if space["space_type"] != expected:
                    raise SocialError("post_surface_space_type_mismatch")
                membership = db.execute(
                    "SELECT 1 FROM memberships WHERE space_id=? AND participant_id=?",
                    (space_id, author_id),
                ).fetchone()
                if not membership:
                    self._record(db, author_id, "post", post_id, "publish",
                                 "HOLD", "author_not_a_space_member")
                    db.commit()
                    raise SocialError("space_membership_required")
            elif surface == "club":
                raise SocialError("club_post_requires_club_space")
            db.execute(
                """INSERT INTO posts
                (id, author_id, surface, space_id, content, visibility, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (post_id, author_id, surface, space_id, content, visibility, self._now()),
            )
            self._record(db, author_id, "post", post_id, "publish",
                         "CONTINUE", "consent_and_membership_verified")
        return self.get_post(post_id)

    def get_post(self, post_id: str) -> dict:
        with self._connect() as db:
            row = db.execute("SELECT * FROM posts WHERE id=?", (post_id,)).fetchone()
            if row is None:
                raise SocialError("post_not_found")
            post = dict(row)
            actor = self._participant(db, post["author_id"])
            post["author"] = {
                "id": actor["id"], "display_name": actor["display_name"],
                "actor_type": actor["actor_type"],
                "autonomy_level": actor["autonomy_level"],
            }
            return post

    def feed(self, surface: str = "network", viewer_id: str | None = None,
             limit: int = 50) -> list[dict]:
        if surface not in POST_SURFACES:
            raise SocialError("invalid_surface")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
            raise SocialError("invalid_feed_limit")
        with self._connect() as db:
            if viewer_id:
                self._participant(db, viewer_id)
            rows = db.execute(
                """SELECT p.*, a.display_name, a.actor_type, a.autonomy_level
                FROM posts p
                JOIN participants a ON a.id=p.author_id
                LEFT JOIN spaces s ON s.id=p.space_id
                WHERE p.surface=? AND (
                    (p.visibility='public' AND (
                        p.space_id IS NULL OR s.visibility='public' OR
                        p.space_id IN (SELECT space_id FROM memberships WHERE participant_id=?)
                    )) OR
                    (p.visibility='members' AND p.space_id IN
                        (SELECT space_id FROM memberships WHERE participant_id=?)) OR
                    (p.visibility='private' AND p.author_id=?)
                )
                ORDER BY p.created_at DESC LIMIT ?""",
                (surface, viewer_id or "", viewer_id or "", viewer_id or "", limit),
            ).fetchall()
            return [dict(row) for row in rows]

    def create_activity(
        self, activity_id: str, space_id: str, organizer_id: str,
        activity_type: str, title: str, starts_at: str
    ) -> dict:
        activity_id = self._required(activity_id, "activity_id", 120)
        activity_type = self._required(activity_type, "activity_type", 60)
        title = self._required(title, "activity_title", 160)
        starts_at = self._required(starts_at, "starts_at", 64)
        try:
            datetime.fromisoformat(starts_at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise SocialError("starts_at_must_be_iso8601") from exc
        with self._connect() as db:
            self._participant(db, organizer_id)
            space = db.execute("SELECT * FROM spaces WHERE id=?", (space_id,)).fetchone()
            if space is None or space["space_type"] != "club":
                raise SocialError("club_space_required")
            if not self._consented(db, organizer_id, "club_host"):
                self._record(db, organizer_id, "activity", activity_id, "create",
                             "HOLD", "missing_club_host_consent")
                db.commit()
                raise SocialError("consent_required:club_host")
            member = db.execute(
                "SELECT 1 FROM memberships WHERE space_id=? AND participant_id=?",
                (space_id, organizer_id),
            ).fetchone()
            if not member:
                raise SocialError("organizer_must_belong_to_club")
            db.execute(
                """INSERT INTO activities
                (id, space_id, organizer_id, activity_type, title, starts_at, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (activity_id, space_id, organizer_id, activity_type, title,
                 starts_at, self._now()),
            )
            self._record(db, organizer_id, "activity", activity_id, "create",
                         "CONTINUE", "club_host_consent_and_membership_verified")
        return self.get_activity(activity_id)

    def get_activity(self, activity_id: str) -> dict:
        with self._connect() as db:
            row = db.execute("SELECT * FROM activities WHERE id=?", (activity_id,)).fetchone()
            if row is None:
                raise SocialError("activity_not_found")
            return dict(row)

    def join_activity(self, activity_id: str, participant_id: str) -> dict:
        with self._connect() as db:
            self._participant(db, participant_id)
            activity = db.execute(
                "SELECT * FROM activities WHERE id=?", (activity_id,)
            ).fetchone()
            if activity is None:
                raise SocialError("activity_not_found")
            member = db.execute(
                "SELECT 1 FROM memberships WHERE space_id=? AND participant_id=?",
                (activity["space_id"], participant_id),
            ).fetchone()
            if not member:
                raise SocialError("club_membership_required")
            if not self._consented(db, participant_id, "club_participate"):
                self._record(db, participant_id, "activity", activity_id, "join",
                             "HOLD", "missing_club_participate_consent")
                db.commit()
                raise SocialError("consent_required:club_participate")
            db.execute(
                "INSERT OR IGNORE INTO activity_participants(activity_id, participant_id, joined_at) VALUES (?, ?, ?)",
                (activity_id, participant_id, self._now()),
            )
            self._record(db, participant_id, "activity", activity_id, "join",
                         "CONTINUE", "membership_and_participation_consent_verified")
        return {"activity_id": activity_id, "participant_id": participant_id, "joined": True}

    def metrics(self) -> dict:
        with self._connect() as db:
            counts = {}
            for table in ("participants", "spaces", "memberships", "posts",
                          "activities", "activity_participants", "social_events"):
                counts[table] = db.execute(
                    f"SELECT COUNT(*) FROM {table}"
                ).fetchone()[0]
            actors = db.execute(
                "SELECT actor_type, COUNT(*) AS n FROM participants GROUP BY actor_type"
            ).fetchall()
            counts["participants_by_actor_type"] = {
                row["actor_type"]: row["n"] for row in actors
            }
            counts["storage"] = "local_sqlite"
            counts["external_services_enabled"] = False
            return counts
