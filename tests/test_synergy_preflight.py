from dataclasses import replace
import unittest

from core.synergy_preflight import (
    LaunchDecision, LaunchPlan, MCPServerProfile, MCPTransport,
    ProjectInspection, classify_project, evaluate_launch,
    server_discovery_candidates,
)


class SynergyPreflightTests(unittest.TestCase):
    def test_static_detection_is_read_only_metadata_classification(self):
        result = classify_project(ProjectInspection(("Gemfile", "config/application.rb")))
        self.assertEqual(result, ("rails_candidate",))

    def test_static_detection_never_runs_project_commands(self):
        inspection = ProjectInspection(("mix.exs", "package.json"))
        self.assertEqual(classify_project(inspection),
                         ("phoenix_or_elixir_candidate", "node_candidate"))

    def test_path_traversal_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "path_traversal"):
            ProjectInspection(("../outside/Gemfile",))

    def test_launch_requires_explicit_approval(self):
        plan = LaunchPlan.build("rails", (("bundle", "exec", "rails", "server"),))
        self.assertEqual(evaluate_launch(plan, explicit_user_approval=False),
                         LaunchDecision.APPROVAL_REQUIRED)

    def test_approval_must_match_exact_plan_digest(self):
        plan = LaunchPlan.build("rails", (("bundle", "exec", "rails", "server"),))
        self.assertEqual(evaluate_launch(plan, explicit_user_approval=True,
                                         approved_plan_sha256="0" * 64),
                         LaunchDecision.REJECTED)

    def test_matching_approval_authorizes_plan_only(self):
        plan = LaunchPlan.build("rails", (("bundle", "exec", "rails", "server"),))
        self.assertEqual(evaluate_launch(plan, explicit_user_approval=True,
                                         approved_plan_sha256=plan.plan_sha256),
                         LaunchDecision.APPROVED)

    def test_changed_command_changes_plan_digest(self):
        first = LaunchPlan.build("rails", (("rails", "server"),))
        second = LaunchPlan.build("rails", (("rails", "console"),))
        self.assertNotEqual(first.plan_sha256, second.plan_sha256)

    def test_hosted_mcp_requires_https(self):
        with self.assertRaisesRegex(ValueError, "must_use_https"):
            MCPServerProfile("hosted", MCPTransport.HOSTED_HTTP,
                             endpoint="http://mcp.example.test")

    def test_local_mcp_requires_explicit_command_but_does_not_spawn_it(self):
        profile = MCPServerProfile("local", MCPTransport.LOCAL_STDIO,
                                   command=("python", "-m", "mcp_server"))
        self.assertFalse(profile.enabled)

    def test_hosted_mcp_profile(self):
        profile = MCPServerProfile("hosted", MCPTransport.HOSTED_HTTP,
                                   endpoint="https://mcp.example.test", enabled=True)
        self.assertEqual(server_discovery_candidates((profile,)), (profile,))

    def test_disabled_profiles_are_not_discovery_candidates(self):
        profile = MCPServerProfile("local", MCPTransport.LOCAL_STDIO,
                                   command=("python", "server.py"))
        self.assertEqual(server_discovery_candidates((profile,)), ())

    def test_local_and_hosted_profiles_cannot_mix_fields(self):
        with self.assertRaisesRegex(ValueError, "must_not_define_local_command"):
            MCPServerProfile("hosted", MCPTransport.HOSTED_HTTP,
                             endpoint="https://mcp.example.test", command=("python", "server.py"))


if __name__ == "__main__":
    unittest.main()
