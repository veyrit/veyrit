"""Policy tests use synthetic strings and no credentials or network services."""

from support import CopyCase, gate


class TreeTests(CopyCase):
    def test_forbidden_paths(self):
        for name in ("x.whl", "x.key", "myKeySet.json", "x.pem", "x.p12", "x.sqlite3-wal", "cache.db-journal",
                     "my-Upwork-copy", "launch-kit.txt", "cache.pyc", ".env", ".env.live", "debug.log"):
            with self.subTest(name=name):
                target = self.root / "docs" / name
                target.touch()
                with self.assertRaisesRegex(gate.Violation, "prohibited|unexpected file"):
                    gate.check_tree(self.root)
                target.unlink()

    def test_cache_directory(self):
        (self.root / "scripts" / "__pycache__").mkdir()
        self.reject("prohibited")

    def test_nested_hidden_directory(self):
        (self.root / ".github" / ".git").mkdir()
        self.reject("unexpected directory")

    def test_missing_tracked_file(self):
        (self.root / ".env.example").unlink()
        self.reject("missing files")

    def test_symlink_to_allowed_file(self):
        self.claims.unlink()
        self.claims.symlink_to(self.readme)
        self.reject("symlink")

    def test_hook_mode(self):
        (self.root / ".githooks/pre-commit").chmod(0o644)
        self.reject("hook not executable")

    def test_offline_defaults(self):
        self.assertEqual((self.root / ".env.example").read_text().splitlines(),
                         ["GIT_PAGER=cat", "PIP_NO_INDEX=1", "PYTHONDONTWRITEBYTECODE=1"])

    def test_guarded_path_patterns(self):
        patterns = "*.whl|*.key|*key*.json|*.pem|*.p12|*.sqlite*|*.db*|*upwork*|*launch-kit*"
        ignored = (self.root / ".gitignore").read_text().splitlines()
        self.assertTrue(set(patterns.split("|")) <= set(ignored))
        self.assertLess(ignored.index(".env.*"), ignored.index("!.env.example"))
        for name in (".githooks/pre-commit", ".github/workflows/secret-scan.yml"):
            self.assertIn(patterns, (self.root / name).read_text())

    def test_staged_secret_scan(self):
        hook = (self.root / ".githooks/pre-commit").read_text()
        self.assertIn("git diff --cached --name-only --no-renames -z", hook)
        self.assertIn("exec gitleaks git --pre-commit --staged --redact --exit-code 1 .", hook)

    def test_ci_pins_and_limits(self):
        for workflow in ("tests", "secret-scan"):
            text = (self.root / f".github/workflows/{workflow}.yml").read_text()
            for term in ("contents: read", "ubuntu-24.04", "timeout-minutes: 10", "persist-credentials: false",
                         "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"):
                self.assertIn(term, text)
            self.assertNotIn(": write", text)
        tests = (self.root / ".github/workflows/tests.yml").read_text()
        self.assertIn("actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0", tests)
        self.assertIn("python -I -B scripts/verify_candidate.py", tests)
        scan = (self.root / ".github/workflows/secret-scan.yml").read_text()
        for term in ("fetch-depth: 0", "git rev-list --all HEAD", "git ls-tree -rz", "--log-opts='--all HEAD'",
                     "--network=none", "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges",
                     "v8.30.1@sha256:b109bc5f8f76a38196a3e413704fc5b9e3c32360bce4e4b603bd6f45b3721dbb"):
            self.assertIn(term, scan)


class PublicLanguageTests(CopyCase):
    def test_all_five_files_scanned(self):
        for name in ("README.md", "docs/CLAIMS.md", "AGENTS.md", "STATE.md", "data/profile_registry.json"):
            with self.subTest(name=name):
                path = self.root / name
                before = path.read_bytes()
                if name == gate.REGISTRY:
                    self.change(path, "The invoice pipeline", "BoOk a CALL")
                else:
                    path.write_bytes(before + b"\nBoOk a CALL\n")
                self.reject("private marker")
                path.write_bytes(before)

    def test_contact_phrases(self):
        for token in ("mailto:", "tel:", "calendly", "t.me/", "wa.me/", "whatsapp", "telegram", "discord.gg",
                      "slack.com", "linkedin.com", "contact me", "book a call", "hire me",
                      "dm me", "message me", "schedule a call"):
            with self.subTest(token=token), self.assertRaisesRegex(gate.Violation, "private marker"):
                gate.check_text("STATE.md", token.upper())

    def test_commercial_phrases(self):
        for token in ("upwork", "/hr", "hourly rate", "fixed-price", "project catalog", "proposal template",
                      "discovery call", "launch-kit", "launch kit", "fixed price", "per hour",
                      "pricing plan", "proposal draft"):
            with self.subTest(token=token), self.assertRaisesRegex(gate.Violation, "private marker"):
                gate.check_text("AGENTS.md", token.title())

    def test_email(self):
        with self.assertRaisesRegex(gate.Violation, "email address"):
            gate.check_text("README.md", "test.user+fake@example.invalid")

    def test_handle(self):
        with self.assertRaisesRegex(gate.Violation, "handle"):
            gate.check_text("docs/CLAIMS.md", "@sample_user")

    def test_telephone_formats(self):
        for number in ("+1 (202) 555-0123", "202.555.0123", "2025550123", "+44 20 7946 0123", "555-0123"):
            with self.subTest(number=number), self.assertRaisesRegex(gate.Violation, "phone number"):
                gate.check_text("README.md", number)

    def test_numbers_in_evidence(self):
        gate.check_text(gate.CLAIMS, "v1.0.1 on 2026-12-03 with ID 479520492 and digest " + "4" * 64)

    def test_retired_wording(self):
        phrases = (
            "100% uptime", "zero bugs", "guaranteed", "unhackable", "tamper-proof", "cryptographically proven",
            "bank-grade", "military-grade", "enterprise-proven", "trusted by", "clients include",
            "battle-tested in production", "exactly-once across the internet", "arbitrary SQL",
            "byte-identical .xlsx", "nearest-rank", "zero dependencies across all eight",
        )
        for name in ("README.md", "docs/CLAIMS.md"):
            for phrase in phrases:
                with self.subTest(name=name, phrase=phrase), self.assertRaisesRegex(gate.Violation, "retired"):
                    gate.check_text(name, "Never " + phrase.upper())

    def test_contradictions_appended_to_valid_documents(self):
        for path in (self.readme, self.claims):
            original = path.read_text()
            for phrase in ("localhost", "::1", "127.0.0.2", "sources must share", "cold OS cache",
                           "binary64 numeric cells", "ten deciles", "10 deciles", "nearest-rank"):
                with self.subTest(path=path, phrase=phrase):
                    path.write_text(original + phrase + "\n")
                    self.reject("retired|other loopback")
            path.write_text(original)

    def test_obfuscated_markers(self):
        for text in ("book\na\tcall", "maIlto%3A", "hire&#32;me", "up\u200bwork", "ＴＥＬ："):
            with self.subTest(text=text), self.assertRaises(gate.Violation):
                gate.check_text("STATE.md", text)

    def test_bare_urls(self):
        for url in ("https://example.org", "http://github.com/veyrit/", "//example.org", "www.example.org"):
            with self.subTest(url=url), self.assertRaisesRegex(gate.Violation, "URL"):
                gate.check_text("AGENTS.md", "See " + url)

    def test_quantile_formula(self):
        gate.check_text("README.md", "`(q * (n - 1)) // 100`")
