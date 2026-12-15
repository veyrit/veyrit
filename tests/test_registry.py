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
        self.assertEqual((self.hub["tests_passed"], self.hub["mutations_killed"]), (213, 78))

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
        self.hub["tests_passed"] = 213.0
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
        self.reject("per-package counts")

    def test_compensating_mutation_counts(self):
        self.systems[0]["mutations_killed"] -= 1
        self.systems[7]["mutations_killed"] += 1
        self.reject_registry("per-package counts")

    def test_reconciliation_checks_required(self):
        self.systems[0]["mutations_killed"] = 0
        self.reject_registry("integer required for mutations_killed")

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
        for key in ("static_files", "sample_artifacts", "evidence_pngs", "walkthrough_videos"):
            with self.subTest(key=key):
                self.hub[key] += 1
                self.reject_registry("hub inventory")
                self.hub[key] -= 1

    def test_hub_identity_and_lineage(self):
        for key, replacement in (
            ("release_tree", self.systems[7]["release_tree"]),
            ("github_release_id", 479520492),
            ("prior_release_tag", "v1.0.0"),
            ("prior_release_commit", self.hub["release_commit"]),
            ("portfolio_registry_sha256", self.hub["site_sha256"]),
            ("release_url", self.hub["release_url"].replace("v1.0.2", "v1.0.1")),
        ):
            with self.subTest(key=key):
                old = self.hub[key]
                self.hub[key] = replacement
                self.reject_registry("hub release")
                self.hub[key] = old

    def test_release_tag_and_link_changed_together(self):
        for record in self.systems:
            with self.subTest(slug=record["slug"]):
                tag, url = record["version"], record["release_url"]
                other = "v1.0.0" if tag == "v1.0.1" else "v1.0.1"
                record.update(version=other, release_url=url.replace(tag, other))
                self.reject_registry("release links")
                record.update(version=tag, release_url=url)

    def test_qa_release_substitutions(self):
        qa = self.systems[7]
        for key, replacement in (
            ("release_commit", "409eecf0a6030910da85d9a31f38f3318fa46bbc"),
            ("release_tree", "5fe82c703b3308294433adef918f444e21c3d8b5"),
            ("wheel_filename", qa["wheel_filename"].replace("1.0.1", "1.0.0")),
            ("wheel_sha256", "7822503edb47e7acda0f8e5ae9cdff8a05ffe96c1e9a69447a07635d606f3619"),
            ("architecture_svg_sha256", self.systems[6]["architecture_svg_sha256"]),
        ):
            with self.subTest(key=key):
                old = qa[key]
                qa[key] = replacement
                self.reject_registry("QA release")
                qa[key] = old

    def test_benchmark_host_and_revision_pairs(self):
        for index, left, right, reason in (
            (0, "Huawei", "Lenovo Debian 13", "reconciliation benchmark"),
            (0, "57.883", "44.086", "reconciliation benchmark"),
            (3, "Huawei", "Lenovo Debian 13", "MCP benchmark"),
            (3, "44.237", "18.141", "MCP benchmark"),
            (3, "84fce25ca552a6819f903c706b06a3d26376b3c0", self.systems[3]["release_commit"], "MCP benchmark"),
        ):
            with self.subTest(index=index, left=left):
                record = self.systems[index]
                old = record["benchmark_summary"]
                self.assertEqual((old.count(left), old.count(right)), (1, 1))
                record["benchmark_summary"] = old.replace(left, "SWAP").replace(right, left).replace("SWAP", right)
                self.reject_registry(reason)
                record["benchmark_summary"] = old

    def test_reconciliation_trial_conditions(self):
        record = self.systems[0]
        old = record["benchmark_summary"]
        for term in ("without flushing OS caches", "Step 67", "write-only", "three-trial", "single"):
            with self.subTest(term=term):
                record["benchmark_summary"] = old.replace(term, "")
                self.reject_registry("reconciliation benchmark")
        record["benchmark_summary"] = old.replace("ac632062ef5378dd0dae3bf6e663c08dcdc10822", record["release_commit"])
        self.reject_registry("reconciliation benchmark")

    def test_qa_historical_timing(self):
        qa = self.systems[7]
        old = qa["benchmark_summary"]
        for term, new in (("v1.0.0", qa["version"]), ("409eecf0a6030910da85d9a31f38f3318fa46bbc", qa["release_commit"])):
            with self.subTest(term=term):
                qa["benchmark_summary"] = old.replace(term, new)
                self.reject_registry("historical QA benchmark")

    def test_bundle_has_no_csv_rate(self):
        self.systems[7]["benchmark_summary"] += " verify_regression_bundle processed 100 CSV rows/s."
        self.reject_registry("bundle measurement")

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
