"""Adversarial registry edits, including internally consistent substitutions."""

import json
from support import CopyCase, build, gate


class RegistryTests(CopyCase):
    def reject_registry(self, pattern):
        raw = (json.dumps(self.data, indent=2) + "\n").encode()
        self.registry.write_bytes(raw)
        with self.assertRaisesRegex(gate.Violation, pattern):
            if pattern == "frozen registry":
                gate.load_registry(self.registry.read_bytes())
            else:
                # Exercise semantic checks before the independent byte pin can reject the edit.
                gate.check_registry(json.loads(self.registry.read_bytes()))

    def test_locked_releases(self):
        self.assertEqual(gate.load_registry(self.registry.read_bytes()), self.data)
        self.assertEqual([r["order"] for r in self.systems], list(range(1, 9)))
        self.assertEqual([r["tier"] for r in self.systems], [1] * 4 + [2] * 4)

    def test_count_vectors(self):
        self.assertEqual([r["tests_passed"] for r in self.systems], [163, 78, 117, 306, 399, 403, 446, 922])
        self.assertEqual([r["mutations_killed"] for r in self.systems], [4, 86, 75, 226, 135, 169, 213, 298])
        self.assertEqual(self.systems[1]["extra_cli_checks"], 151)
        self.assertEqual((self.hub["tests_passed"], self.hub["mutations_killed"]), (210, 75))

    def test_dependency_split(self):
        self.assertEqual([r["runtime_dependencies"] for r in self.systems],
                         [["openpyxl==3.1.5"], ["pypdf==6.21.4"]] + [[]] * 6)
        self.assertIn("vendored offline wheel", self.systems[1]["dependency_notes"])

    def test_duplicate_key_even_when_values_match(self):
        self.change(self.registry, '"order": 1,', '"order": 1, "order": 1,')
        self.reject("duplicate key")

    def test_malformed_json(self):
        self.registry.write_text('{"systems": [')
        with self.assertRaises(json.JSONDecodeError):
            gate.load_registry(self.registry.read_bytes())

    def test_extra_top_level(self):
        self.data["notes"] = {}
        self.reject_registry("registry fields")

    def test_unknown_system_field(self):
        self.systems[3]["live_snapshot_url"] = gate.SITE
        self.reject_registry("record fields")

    def test_missing_release_field(self):
        del self.hub["static_files"]
        self.reject_registry("record fields")

    def test_missing_invoice_note(self):
        del self.systems[1]["dependency_notes"]
        self.reject_registry("record fields")

    def test_boolean_is_not_an_integer(self):
        self.systems[0]["order"] = True
        self.reject_registry("integer required")

    def test_float_count(self):
        self.hub["tests_passed"] = 210.0
        self.reject_registry("integer required")

    def test_blank_package_name(self):
        self.systems[0]["package_name"] = " "
        self.reject_registry("text required")

    def test_missing_system(self):
        self.systems.pop()
        self.reject_registry("eight systems")

    def test_duplicate_order(self):
        self.systems[4]["order"] = 4
        self.reject_registry("release order")

    def test_swapped_slugs(self):
        self.systems[2]["slug"], self.systems[3]["slug"] = self.systems[3]["slug"], self.systems[2]["slug"]
        self.reject_registry("release order")

    def test_wrong_tier(self):
        self.systems[4]["tier"] = 1
        self.reject_registry("release tier")

    def test_license(self):
        self.systems[0]["license"] = "BSD"
        self.reject_registry("package contract")

    def test_python_range(self):
        self.systems[1]["python_requires"] = ">=3.12"
        self.reject_registry("package contract")

    def test_commit_shape(self):
        self.systems[0]["release_commit"] = "z" * 40
        self.reject_registry("Git SHA")

    def test_tree_shape(self):
        self.hub["release_tree"] = "a" * 39
        self.reject_registry("Git SHA")

    def test_digest_shape(self):
        for field in ("wheel_sha256", "architecture_svg_sha256"):
            with self.subTest(field=field):
                old = self.systems[2][field]
                self.systems[2][field] = "1" * 63
                self.reject_registry("SHA-256")
                self.systems[2][field] = old

    def test_well_formed_substitution(self):
        for field in ("wheel_sha256", "architecture_svg_sha256", "release_commit", "release_tree"):
            with self.subTest(field=field):
                old = self.systems[0][field]
                self.systems[0][field] = "f" * len(old)
                self.reject_registry("frozen registry")
                self.systems[0][field] = old

    def test_self_consistent_rebuild_cannot_move_baseline(self):
        self.systems[0]["tests_passed"] += 1
        self.systems[1]["tests_passed"] -= 1
        self.registry.write_text(json.dumps(self.data, indent=2) + "\n")
        build.build(self.root)
        self.reject("frozen registry")

    def test_hub_commit(self):
        self.hub["release_commit"] = "0" * 40
        self.reject_registry("hub release")

    def test_hub_version(self):
        self.hub["version"] = "v1.0.0"
        self.reject_registry("hub release")

    def test_hub_site_digest(self):
        self.hub["site_sha256"] = "0" * 64
        self.reject_registry("hub release")

    def test_changed_hub_evidence(self):
        self.hub["evidence_pngs"] = 13
        self.reject_registry("frozen registry")

    def test_bridge_commit(self):
        self.systems[5]["release_commit"] = self.systems[5]["prior_release_commit"]
        self.reject_registry("bridge release")

    def test_bridge_prior_tag(self):
        self.systems[5]["prior_release_tag"] = "v0.9.0"
        self.reject_registry("bridge release")

    def test_bridge_sqlite_requirement(self):
        self.systems[5]["sqlite_requires"] = ">=3.36.0"
        self.reject_registry("bridge release")

    def test_bridge_downgrade(self):
        self.systems[5]["version"] = "v1.0.0"
        self.reject_registry("release links")

    def test_wrong_release_route(self):
        record = self.systems[2]
        for field in ("repo_url", "release_url", "ci_url", "case_study_url"):
            with self.subTest(field=field):
                old = record[field]
                record[field] = self.systems[1][field]
                self.reject_registry("release links")
                record[field] = old

    def test_snapshot_vintage(self):
        self.systems[2]["live_snapshot_vintage"] = "2026-12-04"
        self.reject_registry("dashboard vintage")

    def test_snapshot_not_case_study(self):
        self.systems[2]["live_snapshot_url"] = self.systems[2]["case_study_url"]
        self.reject_registry("dashboard vintage")

    def test_dependency_type(self):
        self.systems[1]["runtime_dependencies"] = "pypdf==6.21.4"
        self.reject_registry("dependency list")

    def test_new_dependency(self):
        self.systems[7]["runtime_dependencies"] = ["helper"]
        self.reject_registry("dependency pin")

    def test_direct_pin(self):
        self.systems[0]["runtime_dependencies"] = ["openpyxl"]
        self.reject_registry("dependency pin")

    def test_cli_separate(self):
        self.systems[1]["extra_cli_checks"] += 1
        self.reject_registry("invoice CLI checks")

    def test_package_test_sum(self):
        self.systems[7]["tests_passed"] += 1
        self.hub["tests_passed"] -= 1
        self.reject_registry("package total for tests_passed")

    def test_package_kill_sum(self):
        self.systems[3]["mutations_killed"] -= 1
        self.hub["mutations_killed"] += 1
        self.reject_registry("package total for mutations_killed")

    def test_overall_test_sum(self):
        self.hub["tests_passed"] += 1
        self.reject_registry("overall total for tests_passed")

    def test_overall_kill_sum(self):
        self.hub["mutations_killed"] -= 1
        self.reject_registry("overall total for mutations_killed")
