"""Tests for the CEUNIA Network + Club Social Albedrío MVP."""
import os
import tempfile
import unittest

from core.social import SocialError, SocialPlatform


class SocialPlatformTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.temp.name, "social.sqlite3")
        self.social = SocialPlatform(self.db)
        self.social.register_participant("human-1", "Persona", "human")
        self.social.register_participant("ai-1", "Asistente", "ai_assistant", 1)
        self.social.register_participant("hybrid-1", "Singular", "hybrid", 0)
        self.social.set_consent("human-1", "social_publish", True)
        self.social.set_consent("human-1", "club_host", True)
        self.social.set_consent("human-1", "club_participate", True)
        self.social.set_consent("ai-1", "social_publish", True)
        self.social.set_consent("ai-1", "club_participate", True)
        self.social.set_consent("hybrid-1", "social_publish", True)

    def tearDown(self):
        self.temp.cleanup()

    def test_actor_identity_is_explicit(self):
        profile = self.social.get_participant("ai-1")
        self.assertEqual(profile["actor_type"], "ai_assistant")
        self.assertEqual(profile["autonomy_level"], 1)

    def test_human_cannot_be_assigned_ai_autonomy_level(self):
        with self.assertRaises(SocialError):
            self.social.register_participant("human-2", "Persona 2", "human", 2)

    def test_missing_consent_holds_publication(self):
        self.social.register_participant("no-consent", "Sin permiso", "human")
        with self.assertRaisesRegex(SocialError, "consent_required:social_publish"):
            self.social.publish_post("post-no", "no-consent", "Hola")
        with self.assertRaises(SocialError):
            self.social.get_post("post-no")

    def test_network_post_is_published_with_actor_attribution(self):
        post = self.social.publish_post("post-1", "ai-1", "Publicación de prueba")
        self.assertEqual(post["surface"], "network")
        self.assertEqual(post["author"]["actor_type"], "ai_assistant")


    def test_held_action_is_persisted_in_pa_trace(self):
        self.social.register_participant("no-consent", "Sin permiso", "human")
        with self.assertRaises(SocialError):
            self.social.publish_post("held-post", "no-consent", "Intento")
        metrics = self.social.metrics()
        self.assertGreaterEqual(metrics["social_events"], 1)

    def test_members_only_post_requires_a_space(self):
        with self.assertRaisesRegex(SocialError, "members_visibility_requires_space"):
            self.social.publish_post(
                "members-no-space", "human-1", "Solo integrantes",
                visibility="members"
            )

    def test_consent_revocation_blocks_future_posts(self):
        self.social.set_consent("human-1", "social_publish", False)
        with self.assertRaisesRegex(SocialError, "consent_required:social_publish"):
            self.social.publish_post("post-revoked", "human-1", "No publicar")

    def test_club_space_and_activity_require_host_consent(self):
        self.social.set_consent("human-1", "club_host", False)
        with self.assertRaisesRegex(SocialError, "consent_required:club_host"):
            self.social.create_space("club-1", "club", "Club", "public", "human-1")

    def test_club_activity_requires_membership_and_participation_consent(self):
        self.social.create_space("club-1", "club", "Club Albedrío", "public", "human-1")
        activity = self.social.create_activity(
            "event-1", "club-1", "human-1", "music", "Sesión DJ",
            "2026-12-20T21:00:00-03:00"
        )
        self.assertEqual(activity["status"], "scheduled")
        self.social.join_space("club-1", "ai-1")
        self.social.set_consent("ai-1", "club_participate", False)
        with self.assertRaisesRegex(SocialError, "consent_required:club_participate"):
            self.social.join_activity("event-1", "ai-1")

    def test_private_space_blocks_public_join(self):
        self.social.create_space("private-club", "club", "Privado", "private", "human-1")
        with self.assertRaisesRegex(SocialError, "private_space_requires_invitation"):
            self.social.join_space("private-club", "ai-1")

    def test_club_posts_require_club_space_and_membership(self):
        self.social.create_space("club-1", "club", "Club", "public", "human-1")
        with self.assertRaisesRegex(SocialError, "space_membership_required"):
            self.social.publish_post(
                "club-post-1", "ai-1", "Hola club", surface="club",
                space_id="club-1"
            )
        self.social.join_space("club-1", "ai-1")
        post = self.social.publish_post(
            "club-post-2", "ai-1", "Hola club", surface="club",
            visibility="members", space_id="club-1"
        )
        self.assertEqual(post["surface"], "club")

    def test_feed_separates_network_and_club_surfaces(self):
        self.social.publish_post("network-1", "human-1", "En la red")
        self.social.create_space("club-1", "club", "Club", "public", "human-1")
        self.social.publish_post(
            "club-1-post", "human-1", "En el club", surface="club",
            space_id="club-1"
        )
        self.assertEqual(len(self.social.feed("network", "human-1")), 1)
        self.assertEqual(len(self.social.feed("club", "human-1")), 1)

    def test_private_post_is_visible_only_to_author(self):
        self.social.publish_post(
            "private-post", "human-1", "Contenido privado",
            visibility="private"
        )
        self.assertEqual(len(self.social.feed("network", "human-1")), 1)
        self.assertEqual(len(self.social.feed("network", "ai-1")), 0)


    def test_public_post_in_private_space_is_not_publicly_discoverable(self):
        self.social.create_space("private-club", "club", "Privado", "private", "human-1")
        self.social.publish_post(
            "private-club-post", "human-1", "Solo integrantes",
            surface="club", visibility="public", space_id="private-club"
        )
        self.assertEqual(len(self.social.feed("club", "human-1")), 1)
        self.assertEqual(len(self.social.feed("club", "ai-1")), 0)

    def test_social_metrics_report_local_only_scope(self):
        metrics = self.social.metrics()
        self.assertEqual(metrics["participants"], 3)
        self.assertEqual(metrics["participants_by_actor_type"]["hybrid"], 1)
        self.assertFalse(metrics["external_services_enabled"])

    def test_invalid_visibility_is_rejected(self):
        with self.assertRaisesRegex(SocialError, "invalid_visibility"):
            self.social.publish_post(
                "bad-visibility", "human-1", "Texto", visibility="world"
            )


if __name__ == "__main__":
    unittest.main()
