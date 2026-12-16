import unittest

from ceunia.club_albedrio import (
    ConsentScope,
    ControlMode,
    DigitalIdentity,
    EntityKind,
    Participation,
    PresenceMode,
    may_create_oneclick_invitation,
    may_start_collaboration,
)


class ClubAlbedrioIdentityTests(unittest.TestCase):
    def test_human_avatar_requires_human_controller(self):
        with self.assertRaises(ValueError):
            DigitalIdentity(
                entity_id="avatar-1",
                kind=EntityKind.HUMAN_AVATAR,
                display_label="Avatar humano",
                declared_origin="user-created",
            )

    def test_agent_must_be_identified_as_technology_and_have_responsible_controller(self):
        agent = DigitalIdentity(
            entity_id="agent-1",
            kind=EntityKind.TECHNOLOGICAL_AGENT,
            display_label="Agente tecnológico",
            declared_origin="provider/model declared",
            controller_id="operator-1",
            control_mode=ControlMode.AGENT,
        )
        self.assertEqual(agent.kind, EntityKind.TECHNOLOGICAL_AGENT)

    def test_avatar_requires_human_or_shared_control(self):
        with self.assertRaises(ValueError):
            DigitalIdentity(
                entity_id="avatar-1",
                kind=EntityKind.HUMAN_AVATAR,
                display_label="Avatar",
                declared_origin="user-created",
                controller_id="human-1",
                control_mode=ControlMode.AGENT,
            )

    def test_social_presence_does_not_imply_oneclick_consent(self):
        person = Participation(
            entity_id="human-1",
            space_id="dance-floor",
            presence_mode=PresenceMode.MIXED,
            consents=frozenset({ConsentScope.SPACE_PRESENCE, ConsentScope.DIRECT_CONTACT}),
        )
        self.assertFalse(may_create_oneclick_invitation([person]))

    def test_oneclick_invitation_requires_every_participant_to_opt_in(self):
        opted_in = Participation(
            entity_id="human-1",
            space_id="project-room",
            presence_mode=PresenceMode.VIRTUAL,
            consents=frozenset({ConsentScope.ONECLICK_WORK_INVITATIONS}),
        )
        not_opted_in = Participation(
            entity_id="human-2",
            space_id="project-room",
            presence_mode=PresenceMode.PHYSICAL,
        )
        self.assertFalse(may_create_oneclick_invitation([opted_in, not_opted_in]))
        self.assertTrue(may_create_oneclick_invitation([opted_in]))

    def test_revocation_removes_future_invitation_eligibility(self):
        participant = Participation(
            entity_id="human-1",
            space_id="project-room",
            presence_mode=PresenceMode.VIRTUAL,
            consents=frozenset({ConsentScope.ONECLICK_WORK_INVITATIONS}),
        )
        revoked = participant.revoke(ConsentScope.ONECLICK_WORK_INVITATIONS)
        self.assertTrue(may_create_oneclick_invitation([participant]))
        self.assertFalse(may_create_oneclick_invitation([revoked]))

    def test_full_revocation_stops_all_participation_permissions(self):
        participant = Participation(
            entity_id="human-1",
            space_id="lounge",
            presence_mode=PresenceMode.PHYSICAL,
            consents=frozenset({ConsentScope.SPACE_PRESENCE, ConsentScope.COLLABORATION}),
        )
        revoked = participant.revoke()
        self.assertFalse(revoked.permits(ConsentScope.SPACE_PRESENCE))
        self.assertFalse(may_start_collaboration([revoked]))

    def test_collaboration_requires_each_persons_consent(self):
        first = Participation(
            entity_id="human-1",
            space_id="studio",
            presence_mode=PresenceMode.MIXED,
            consents=frozenset({ConsentScope.COLLABORATION}),
        )
        second = Participation(
            entity_id="human-2",
            space_id="studio",
            presence_mode=PresenceMode.VIRTUAL,
        )
        self.assertFalse(may_start_collaboration([first, second]))


if __name__ == "__main__":
    unittest.main()
