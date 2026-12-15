"""Check the closed offline profile export without consulting Git or the network."""

from fnmatch import fnmatchcase
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import posixpath
import re
import sys
import unicodedata
from urllib.parse import unquote

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_profile

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "data/profile_registry.json"
CLAIMS = "docs/CLAIMS.md"
MARKDOWN = ("README.md", CLAIMS, "AGENTS.md", "STATE.md")
PROFILE = (REGISTRY, "README.md", CLAIMS, "LICENSE")
FILES = frozenset({
    *PROFILE, *MARKDOWN, ".env.example", ".gitignore", ".githooks/pre-commit",
    ".github/workflows/tests.yml", ".github/workflows/secret-scan.yml",
    "scripts/build_profile.py", "scripts/verify_profile.py", "scripts/verify_mutations.py",
    "scripts/verify_candidate.py", "tests/support.py", "tests/test_registry.py",
    "tests/test_documents.py", "tests/test_hygiene.py",
})
DIRECTORIES = {str(p) for name in FILES for p in Path(name).parents}
PROHIBITED = ("*.whl", "*.key", "*key*.json", "*.pem", "*.p12", "*.sqlite*", "*.db*",
              "*upwork*", "*launch-kit*", "*.pyc", "__pycache__")
REGISTRY_SHA256 = "206641b437cd4eba82a68af7a0c1bec4ee779b3872a294ed9e8effdf9c6cf10a"
LICENSE_SHA256 = "7af878bdeddcf3e6ea07cc4e8e1d640e253432c17ce8f9d6610b32f594d6e9c5"
SITE = "https://veyrit.github.io/"
GITHUB = "https://github.com/veyrit/"
SLUGS = (
    "reconciliation-engine", "invoice-extraction-pipeline", "ops-pipeline-dashboard",
    "zero-trust-mcp", "data-cleaner-scrambler", "webhook-sync-bridge",
    "executive-reporting-engine", "data-qa-harness",
)
PACKAGE_COUNTS = (
    (163, 4), (78, 86), (117, 75), (306, 226),
    (399, 135), (403, 169), (446, 213), (922, 298),
)
DEPENDENCIES = {1: ["openpyxl==3.1.5"], 2: ["pypdf==6.21.4"]}
HUB_FIELDS = """
repo repo_url live_url version release_url release_commit release_tree site_sha256
github_release_id prior_release_tag prior_release_commit portfolio_registry_sha256
tests_passed mutations_killed static_files sample_artifacts evidence_pngs walkthrough_videos
""".split()
SYSTEM_FIELDS = """
order tier slug version release_commit release_tree package_name license python_requires
runtime_dependencies wheel_filename wheel_sha256 architecture_svg_sha256 tests_passed
mutations_killed repo_url case_study_url release_url ci_url benchmark_summary
""".split()
EXTRAS = {
    2: ["extra_cli_checks", "dependency_notes"],
    3: ["live_snapshot_url", "live_snapshot_vintage"],
    6: ["sqlite_requires", "prior_release_tag", "prior_release_commit"],
}
NUMBERS = {
    "order", "tier", "tests_passed", "mutations_killed", "extra_cli_checks", "github_release_id",
    "static_files", "sample_artifacts", "evidence_pngs", "walkthrough_videos",
}


class Violation(ValueError):
    """A candidate failed a named publication check."""


def require(condition, message):
    if not condition:
        raise Violation(message)


def check_tree(root):
    found = set()

    def inspect(directory):
        for path in sorted(directory.iterdir()):
            name = path.relative_to(root).as_posix()
            if name == ".git":
                continue
            require(not path.is_symlink(), f"symlink at {name}")
            require(not any(fnmatchcase(path.name.casefold(), p) for p in PROHIBITED), f"prohibited {name}")
            if path.is_dir():
                require(name in DIRECTORIES, f"unexpected directory {name}")
                inspect(path)
            else:
                require(name in FILES and path.is_file(), f"unexpected file {name}")
                found.add(name)

    inspect(root)
    require(found == FILES, f"missing files {sorted(FILES - found)}")
    require((root / ".githooks/pre-commit").stat().st_mode & 0o111 == 0o111, "hook not executable")


def profile_digest(root):
    digest = sha256()
    for name in sorted(PROFILE):
        digest.update(name.encode() + b"\0" + sha256((root / name).read_bytes()).digest())
    return digest.hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate key {key}")
        result[key] = value
    return result


def check_record(record, fields):
    require(type(record) is dict and set(record) == set(fields), "record fields")
    for key, value in record.items():
        if key in NUMBERS:
            require(type(value) is int and value > 0, f"integer required for {key}")
        elif key == "runtime_dependencies":
            require(type(value) is list and all(type(d) is str for d in value), "dependency list")
        else:
            require(type(value) is str and value.strip(), f"text required for {key}")
            if key.endswith(("_commit", "_tree")):
                require(re.fullmatch("[a-f0-9]{40}", value), f"Git SHA for {key}")
            if key.endswith("_sha256"):
                require(re.fullmatch("[a-f0-9]{64}", value), f"SHA-256 for {key}")


def check_registry(data):
    require(type(data) is dict and set(data) == {"case_study_hub", "systems"}, "registry fields")
    hub, systems = data["case_study_hub"], data["systems"]
    check_record(hub, HUB_FIELDS)
    require(hub["repo"] == "veyrit/veyrit.github.io" and hub["repo_url"] == GITHUB + "veyrit.github.io"
            and hub["live_url"] == SITE and hub["version"] == "v1.0.2"
            and hub["release_url"] == hub["repo_url"] + "/releases/tag/v1.0.2"
            and hub["release_commit"] == "56c5a4725d821b335de50d476bb9543e913018a5"
            and hub["release_tree"] == "14826f128649cc6c4c8c82c19b70dec008984295"
            and hub["github_release_id"] == 483572697
            and hub["prior_release_tag"] == "v1.0.1"
            and hub["prior_release_commit"] == "3dc3229fa33181958bb4be6e1bb5d57fd666d1da"
            and hub["portfolio_registry_sha256"] == "55c066ad8756ca50e7d8a1de9ed227d9c7a7cb9eab4d740b99169c5d56ba7156"
            and hub["site_sha256"] == "7865a1b68d046704e35d8a95938c497d6b22cd58ba60a0d42cc3081ac9130520",
            "hub release")
    require((hub["static_files"], hub["sample_artifacts"], hub["evidence_pngs"],
             hub["walkthrough_videos"]) == (75, 26, 12, 8), "hub inventory")
    require(type(systems) is list and len(systems) == 8, "eight systems required")
    for i, (record, slug) in enumerate(zip(systems, SLUGS, strict=True), 1):
        check_record(record, SYSTEM_FIELDS + EXTRAS.get(i, []))
        require(record["order"] == i and record["slug"] == slug, "release order")
        require(record["tier"] == (1 if i <= 4 else 2), "release tier")
        require(record["license"] == "MIT" and record["python_requires"] == ">=3.13,<3.14",
                "package contract")
        tag = "v1.0.1" if i in (6, 8) else "v1.0.0"
        repo = GITHUB + slug
        require(record["version"] == tag and record["repo_url"] == repo
                and record["release_url"] == f"{repo}/releases/tag/{tag}"
                and record["ci_url"] == repo + "/actions/workflows/tests.yml"
                and record["case_study_url"] == f"{SITE}case-studies/{slug}/", "release links")
        require(record["runtime_dependencies"] == DEPENDENCIES.get(i, []), "dependency pin")
    require(sum(not s["runtime_dependencies"] for s in systems) == 6, "dependency split")
    require(systems[1]["extra_cli_checks"] == 151, "invoice CLI checks")
    require(systems[2]["live_snapshot_url"] == SITE + "ops-pipeline-dashboard/"
            and systems[2]["live_snapshot_vintage"] == "2026-12-03", "dashboard vintage")
    bridge = systems[5]
    require(bridge["release_commit"] == "4c2f12f1cddc71a768885e87d70615df519d8bad"
            and bridge["sqlite_requires"] == ">=3.37.0" and bridge["prior_release_tag"] == "v1.0.0"
            and bridge["prior_release_commit"] == "5e2c9b6a311921b0b5c13d9344c08ea3ef2e538b",
            "bridge release")
    qa = systems[7]
    require(qa["release_commit"] == "4a26ec50b72dacf31a799c2ee529694751ac28e0"
            and qa["release_tree"] == "3ceb800f8da3b7544d7bedbbe0d200cb6bec87c7"
            and qa["wheel_filename"] == "data_qa_harness-1.0.1-py3-none-any.whl"
            and qa["wheel_sha256"] == "5857efd8e50029b0fd60f37374a02659be71e745c04e2ff0b8ccd0603cc4e149"
            and qa["architecture_svg_sha256"] == "628f580c484993f4f7f45e6d135c6af91e523eba2d47718bf98b4fc428c2f257",
            "QA release")
    for field, packages, all_repos in (("tests_passed", 2834, 3047), ("mutations_killed", 1206, 1284)):
        count = sum(s[field] for s in systems)
        require(count == packages, f"package total for {field}")
        require(count + hub[field] == all_repos, f"overall total for {field}")

    counts = tuple((s["tests_passed"], s["mutations_killed"]) for s in systems)
    require(counts == PACKAGE_COUNTS, "per-package counts")
    check_benchmarks(systems)


def check_benchmarks(systems):
    reconciliation = systems[0]["benchmark_summary"]
    require("full schema v4 CLI ran from startup through export on 100,000 synthetic rows per side. "
            "Huawei Step 67 re-read and hashed both inputs before each trial without flushing OS caches. "
            "The three-trial median with the write-only writer was 57.883 s" in reconciliation
            and "A single Lenovo Debian 13 run at commit ac632062ef5378dd0dae3bf6e663c08dcdc10822 "
            "took 44.086 s" in reconciliation, "reconciliation benchmark")
    mcp = systems[3]["benchmark_summary"]
    require(mcp == "At commit 84fce25ca552a6819f903c706b06a3d26376b3c0, the 1,000-row region_totals "
            "summary over stdio MCP had a Huawei 3-trial p50 of 44.237 ms. Lenovo Debian 13 reported "
            "18.141 ms at commit b665e66a6ab45865fe00ea2b65d6536d759bdb3b.", "MCP benchmark")
    qa = systems[7]["benchmark_summary"]
    require("historical Huawei benchmark used 50,000 rows in 3 trials at v1.0.0 commit "
            "409eecf0a6030910da85d9a31f38f3318fa46bbc." in qa, "historical QA benchmark")
    require(qa.endswith("Verifying the 3-file regression bundle generated from 50,000 input rows "
                        "took 1,027 ms (57,840 KiB peak RSS)."), "bundle measurement")


def load_registry(raw):
    registry = json.loads(raw.decode(), object_pairs_hook=unique_object)
    check_registry(registry)
    # Also freeze valid-looking substitutions, reordered evidence and formatting.
    require(sha256(raw).hexdigest() == REGISTRY_SHA256, "frozen registry digest")
    return registry


PRIVATE = (
    "mailto:", "tel:", "calendly", "t.me/", "wa.me/", "whatsapp", "telegram", "discord.gg",
    "slack.com", "linkedin.com", "contact me", "book a call", "hire me", "upwork", "/hr",
    "hourly rate", "fixed-price", "project catalog", "proposal template", "discovery call",
    "dm me", "message me", "schedule a call", "pricing plan", "proposal draft",
    "launch-kit", "launch kit", "fixed price", "per hour", "discord.com/", "forms.gle/",
)
RETIRED = (
    "100% uptime", "zero bugs", "guaranteed", "unhackable", "tamper-proof",
    "cryptographically proven", "bank-grade", "military-grade", "enterprise-proven", "trusted by",
    "clients include", "battle-tested in production", "exactly-once across the internet",
    "localhost", "::1", "sources must share", "hash-chain heads and the delivery policy",
    "binary64 numeric cells", "ten deciles", "10 deciles", "cold os cache",
    "arbitrary sql", "byte-identical .xlsx", "nearest-rank", "zero dependencies across all eight",
)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(
    r"(?<!\w)(?:\+?(?:\d[ ().-]*){9,14}\d|\+(?:\d[ ().-]*){6,8}\d|"
    r"(?:\(?\d{2,4}\)?[ .-])?\d{3}[ .-]\d{4})(?!\w)"
)
ABSOLUTE = re.compile(r"(?:[a-z][a-z0-9+.-]*:)?//[^\s`<>\"'()\]]+|(?:https?|ftp):|www\.", re.I)


def check_absolute(url):
    require(url.startswith((SITE, GITHUB)) and "\\" not in url, "URL outside allowlist")
    require(not any(p in {".", ".."} for p in url.split("/")), "URL traversal")


def check_text(name, text):
    normalized = unicodedata.normalize("NFKC", unescape(unquote(text)))
    require(not any(unicodedata.category(c) == "Cf" for c in normalized), "invisible formatting")
    folded = " ".join(normalized.casefold().split())
    require(not EMAIL.search(folded), "email address")
    require(not re.search(r"@\w", folded), "social handle")
    require(not PHONE.search(folded), "phone number")
    for token in PRIVATE:
        require(token not in folded, f"private marker in {name}")
    if name in ("README.md", CLAIMS):
        require(not re.search(r"\b127\.(?!0\.0\.1\b)\d+\.\d+\.\d+\b", folded), "other loopback address")
        for token in RETIRED:
            require(token not in folded, f"retired wording in {name}")
    for match in ABSOLUTE.finditer(normalized):
        check_absolute(match.group())


LINK = re.compile(r"\[([^\[\]\n]+)\]\(([^()\s]+)\)")
TAG = re.compile(r"<\s*(?:/?\s*[a-zA-Z]|!|\?)")


def markup(name, text):
    require(text.strip() and text.endswith("\n") and "\r" not in text, f"newline in {name}")
    lines = text.splitlines()
    if name == "README.md":
        require(len(lines) <= 115, "README line cap")
    require(not TAG.search(text), f"raw HTML in {name}")
    fence = None
    width = None
    headings = set()
    for raw in lines:
        line = raw.strip()
        marker = re.match(r"^(`{3,}|~{3,})", line)
        if fence:
            if line == fence:
                fence = None
            continue
        if marker:
            fence = marker[0]
        if line.startswith("|"):
            require(line.endswith("|"), "open table row")
            width = width or line.count("|")
            require(line.count("|") == width, "table width")
        else:
            width = None
        heading = re.fullmatch(r"#{1,6} +(.+)", line)
        if heading:
            headings.add(re.sub(r"[^\w -]", "", heading[1].lower()).replace(" ", "-"))
    require(fence is None, "unbalanced code fence")
    return headings


def check_links(root, documents):
    """Support simple inline links only, with plain ATX headings as fragment targets."""
    headings = {name: markup(name, text) for name, text in documents.items()}
    count = 0
    for name, text in documents.items():
        links = LINK.findall(text)
        require(len(links) == text.count("](") and not re.search(r"(?m)^\s*\[.*?\]:", text),
                "unsupported Markdown link")
        for _, url in links:
            require(not re.search(r"[%\\?\x00-\x1f]", url), "invalid link characters")
            if url.startswith("/") or ":" in url:
                check_absolute(url)
            else:
                path, separator, fragment = url.partition("#")
                target = posixpath.normpath(posixpath.join(posixpath.dirname(name), path)) if path else name
                require(target in FILES and (root / target).is_file(), "missing relative target")
                if separator:
                    require(fragment in headings.get(target, set()), "missing heading")
            count += 1
    return count


# These phrases come from the release evidence, independently of the renderer.
QUALIFICATIONS = {
    "webhook-sync-bridge": (
        "Polling and delivery require loopback HTTP at the literal IPv4 address `127.0.0.1` only",
        "explicit port (1–65535) and a permitted absolute path",
        "Cross-feed ordering requires a shared ordering namespace and comparable monotonic sequences.",
        "receiver must check and persist `Idempotency-Key` atomically with the effect.",
    ),
    "executive-reporting-engine": (
        "integer cents bounded to ±900,719,925,474,099 cents",
        "XLSX worksheet XML stores decimal text in numeric cells.",
        "viewers may use binary floating-point arithmetic and approximate decimal fractions.",
        "two-place display does not establish exact decimal representation.",
        r"`\uXXXX` escapes through U+FFFF and `\UXXXXXXXX` escapes above U+FFFF.",
    ),
    "data-qa-harness": (
        "Each numeric column profile includes 10 lower order-statistic quantiles",
        "p10 through p90 by tens, plus p95",
        "`n` sorted, valid, non-null numeric values, percentile `q` uses zero-based index `(q * (n - 1)) // 100`",
        "Empty inputs have null quantiles.",
        "Only p10 through p90 define the fixed drift-bucket cutpoints.",
        "Equal cutpoints collapse. Values equal to a cutpoint stay in the lower bucket.",
    ),
}


def check_limits(record, readme, section):
    slug = record["slug"]
    if slug in QUALIFICATIONS:
        label = f"`{slug}` `{record['version']}`"
        scope = readme.split("## Scope and operating limits\n")[-1]
        require(label in scope, f"scope version for {slug}")
        bullet = " ".join(scope.split(label)[1].split("\n- ")[0].split())
        for term in QUALIFICATIONS[slug]:
            require(term in bullet and term in section, f"operating limit for {slug}: {term}")
    if slug == "webhook-sync-bridge":
        require("An unfinished or dead-lettered predecessor blocks later events for that entity "
                "until recovery or replay settles it." in section, "delivery blocking")
        require("Detecting privileged SQLite database rewrites requires external retention of both "
                "hash-chain heads. Retain the delivery policy to check historical lease and retry "
                "schedules." in section, "retention requirements")
    if slug == "data-qa-harness":
        require("Bundle verification checks integrity. A consistent FAIL bundle can pass verification "
                "while the dataset still fails its quality gate." in section, "bundle integrity")


def check_evidence(data, readme, claims):
    """Bind each release to its own row and claims section, independently of rendering."""
    hub = data["case_study_hub"]
    packages = "2,834 tests passed and 1,206 mutations killed"
    combined = "3,047 tests passed and 1,284 mutations killed"
    for total in (packages, combined):
        require(readme.count(total) == claims.count(total) == 1, "published release totals")
    require(f"MIT · {packages}." in readme and f"the nine releases recorded {combined}." in readme
            and f"eight CPython 3.13 packages recorded {packages}." in claims
            and f"With the static hub the totals are {combined}." in claims, "release total attribution")
    require("The invoice pipeline also passed 151 CLI checks." in readme
            and "The 151 additional invoice CLI checks are separate." in claims, "invoice CLI qualification")
    require("The case-study hub passed 213 tests and killed 78 mutations." in readme
            and "These totals exclude the profile checks." in claims, "verification scope")
    rows = [line for line in readme.splitlines() if line.startswith("|")]
    require(len(rows) == 10, "system table size")
    require(rows[:2] == ["| System | Evidence | Release · CI | Commit | Runtime | Tests / mutations |",
                         "| --- | --- | --- | --- | --- | ---: |"] and "\n".join(rows) in readme,
            "system table header or layout")
    for record, row in zip(data["systems"], rows[2:], strict=True):
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        slug, commit = record["slug"], record["release_commit"]
        expected = [
            (slug, record["repo_url"]), ("Case study", record["case_study_url"]),
            (record["version"], record["release_url"]), ("CI", record["ci_url"]),
            (commit[:12], record["repo_url"] + "/commit/" + commit),
        ]
        require(len(cells) == 6 and LINK.findall(row) == expected, f"table links for {slug}")
        footprint = {
            1: "`openpyxl==3.1.5`", 2: "`pypdf==6.21.4` [vendored wheel]",
            6: "Stdlib only · SQLite >=3.37",
        }.get(record["order"], "Stdlib only")
        require(cells[4] == footprint, f"table runtime for {slug}")
        counts = f"{record['tests_passed']} / {record['mutations_killed']}"
        if "extra_cli_checks" in record:
            counts += f" (+{record['extra_cli_checks']} CLI)"
        require(cells[-1] == counts, f"table counts for {slug}")
    sha = hub["release_commit"]
    for value in (hub["site_sha256"], f"]({hub['live_url']})", f"]({hub['repo_url']})",
                  f"[{hub['version']}]({hub['release_url']})", f"[{sha[:12]}]({hub['repo_url']}/commit/{sha})"):
        require(readme.count(value) == 1, "hub evidence")
    for record in [hub, *data["systems"]]:
        title = record.get("slug", hub["repo"])
        header = f"\n## {title}\n"
        require(claims.count(header) == 1, f"claims section for {title}")
        section = claims.split(header)[1].split("\n## ")[0]
        for field, label in (("release_commit", "Release commit"), ("release_tree", "Release tree")):
            require(f"- {label} `{record[field]}`" in section, f"claims {field} for {title}")
        for key, value in record.items():
            if key == "prior_release_commit" or key.endswith("_sha256"):
                require(f"`{value}`" in section, f"claims {key} for {title}")
        if "prior_release_tag" in record:
            require(f"- Prior release `{record['prior_release_tag']}` at `{record['prior_release_commit']}`"
                    in section, "claims prior release")
        require(f"[{record['version']}]({record['release_url']})" in section, "claims version")
        require(f"{record['tests_passed']} tests passed · {record['mutations_killed']} mutations killed"
                in section, "claims counts")
        if record is hub:
            require(f"- GitHub release ID `{hub['github_release_id']}`" in section, "claims release ID")
        else:
            require(f"- Wheel `{record['wheel_filename']}`" in section, "claims wheel name")
            check_limits(record, readme, section)
            measurement = section.partition("**Measurement.** ")[2].strip().replace("`", "")
            require(measurement == record["benchmark_summary"], "benchmark context")


def verify(root=ROOT):
    check_tree(root)
    raw = (root / REGISTRY).read_bytes()
    documents = {name: (root / name).read_bytes().decode() for name in MARKDOWN}
    for name, text in {**documents, REGISTRY: raw.decode()}.items():
        check_text(name, text)
    data = load_registry(raw)
    urls = check_links(root, documents)
    check_evidence(data, documents["README.md"], documents[CLAIMS])
    for name, content in build_profile.render(data).items():
        require(documents[name].encode() == content, f"generated bytes differ for {name}")
    require(sha256((root / "LICENSE").read_bytes()).hexdigest() == LICENSE_SHA256, "MIT license digest")
    return {
        "profile_sha256": profile_digest(root),
        "readme_lines": len(documents["README.md"].splitlines()),
        "systems_verified": len(data["systems"]),
        "urls_verified": urls,
    }


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True))
