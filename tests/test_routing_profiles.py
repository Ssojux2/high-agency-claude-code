"""Claude Code roles, model aliases, and routing reference stay consistent."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/high-agency"
AGENT_DIR = PLUGIN / "agents"
SKILL = PLUGIN / "skills/high-agency-coding/SKILL.md"
ROUTING = PLUGIN / "skills/high-agency-coding/references/model-routing.md"
DOCTOR = PLUGIN / "skills/high-agency-doctor/SKILL.md"
REPORT_FIELDS = ("Unit:", "Files:", "Check:", "Cut:", "Open:")

EXPECTED = {
    "high-agency-scout.md": ("haiku", "low"),
    "high-agency-planner.md": ("opus", "high"),
    "high-agency-advisor.md": ("fable", "medium"),
    "high-agency-builder.md": ("sonnet", "medium"),
    "high-agency-verifier.md": ("haiku", "low"),
    "high-agency-deep-critic.md": ("fable", "xhigh"),
}
ROUTES = ("DIRECT", "CHEAP DELEGATE", "BUILDER", "STRONG REASONING", "FRONTIER ESCALATION")


def frontmatter(path: Path) -> dict[str, str]:
    match = re.match(r"---\n(.*?)\n---", path.read_text(encoding="utf-8"), re.S)
    if not match:
        raise AssertionError(f"missing frontmatter: {path}")
    return dict(
        (key.strip(), value.strip())
        for key, value in (line.split(":", 1) for line in match.group(1).splitlines() if ":" in line)
    )


class ClaudeRoleTests(unittest.TestCase):
    def test_expected_role_model_effort_pairs(self):
        self.assertEqual(sorted(path.name for path in AGENT_DIR.glob("*.md")), sorted(EXPECTED))
        for filename, expected in EXPECTED.items():
            data = frontmatter(AGENT_DIR / filename)
            self.assertEqual((data.get("model"), data.get("effort")), expected)

    def test_only_builder_has_write_tools(self):
        for filename in EXPECTED:
            tools = frontmatter(AGENT_DIR / filename).get("tools", "")
            for tool in ("Edit", "Write"):
                self.assertEqual(tool in tools, filename == "high-agency-builder.md", filename)

    def test_fable_roles_are_tool_free(self):
        for filename in ("high-agency-advisor.md", "high-agency-deep-critic.md"):
            data = frontmatter(AGENT_DIR / filename)
            self.assertEqual((data.get("model"), data.get("tools")), ("fable", "[]"))

    def test_no_role_can_spawn_agents(self):
        for filename in EXPECTED:
            self.assertNotRegex(frontmatter(AGENT_DIR / filename).get("tools", ""), r"\b(Agent|Task)\b")

    def test_builder_returns_the_unit_report_and_leaves_git_alone(self):
        text = (AGENT_DIR / "high-agency-builder.md").read_text(encoding="utf-8")
        self.assertIn("high-agency-unit", text)
        self.assertIn("[T1–T4]", text)
        for field in REPORT_FIELDS:
            self.assertIn(field, text)
        self.assertRegex(text, r"do not switch branches, commit, push")

    def test_role_prompts_state_goals_not_procedures(self):
        for filename in EXPECTED:
            body = (AGENT_DIR / filename).read_text(encoding="utf-8").split("\n---", 1)[1]
            self.assertLessEqual(len(body.splitlines()), 25, filename)
            self.assertNotRegex(body, r"(?m)^\s*\d+\. ", filename)


class ClaudeRoutingReferenceTests(unittest.TestCase):
    def setUp(self):
        self.text = ROUTING.read_text(encoding="utf-8")

    def test_every_role_and_route_is_described(self):
        for filename, (model, effort) in EXPECTED.items():
            role = filename.removesuffix(".md")
            self.assertRegex(self.text, rf"`{role}` \| `{model}` / {effort}")
        for route in ROUTES:
            self.assertIn(f"`{route}`", self.text)
        self.assertIn("references/model-routing.md", SKILL.read_text(encoding="utf-8"))

    def test_unit_tiers_map_to_sonnet_opus_fable(self):
        section = self.text[self.text.index("## Unit tiers"):]
        for needle in ("Sonnet / low", "Sonnet / medium", '`model: "opus"`', "Opus / high", "Fable / medium"):
            self.assertIn(needle, section)
        self.assertIn("does not write the code", section)

    def test_current_generation_is_named_without_pinning_ids(self):
        for release in ("Haiku 5.5", "Sonnet 5.6", "Opus 5.6", "Fable 5.2"):
            self.assertIn(release, self.text)
        self.assertIn("snapshot, not a catalog", self.text)
        for path in (SKILL, ROUTING):
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"claude-(?:haiku|sonnet|opus|fable)-\d")
        for filename in EXPECTED:
            self.assertNotRegex(frontmatter(AGENT_DIR / filename)["model"], r"\d")

    def test_runtime_overrides_and_pins_are_respected(self):
        for path in (ROUTING, DOCTOR):
            text = path.read_text(encoding="utf-8")
            for family in ("HAIKU", "SONNET", "OPUS", "FABLE"):
                self.assertIn("ANTHROPIC_DEFAULT_" + family + "_MODEL", text)
            self.assertIn("CLAUDE_CODE_SUBAGENT_MODEL_FORCE", text)
            self.assertIn("availableModels", text)
            self.assertIn("alias", text)
        self.assertIn("family alias only", self.text)
        self.assertIn("never unset or rewrite them", self.text)
        self.assertIn("no API key, SDK install, paid model probe", self.text)

    def test_fallbacks_end_on_the_current_main_model(self):
        section = self.text[self.text.index("## When a model is unavailable"):self.text.index("## Evidence")]
        chains = [line for line in section.splitlines() if line.startswith("- ")]
        self.assertEqual(len(chains), 5)
        for chain in chains:
            self.assertTrue(chain.endswith("current main model"), chain)
        self.assertIn("Fall back once", section)

    def test_routing_is_not_claimed_without_evidence(self):
        self.assertIn("three different facts", self.text)
        self.assertIn("UNVERIFIED", self.text)
        self.assertIn("Never claim a model, role, check, or guard ran", SKILL.read_text(encoding="utf-8"))

    def test_delegation_stays_shallow(self):
        self.assertIn("Two concurrent delegates is the normal ceiling", self.text)
        self.assertIn("cannot spawn agents of their own", self.text)


class ManifestTests(unittest.TestCase):
    def test_manifest_versions_match_marketplace(self):
        plugin = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text())
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(plugin["version"], market["version"])
        self.assertEqual(plugin["version"], market["plugins"][0]["version"])
        self.assertEqual(plugin["description"], market["plugins"][0]["description"])


if __name__ == "__main__":
    unittest.main()
