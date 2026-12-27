"""Exercise actual generators and both publication gates without network access."""
import io
import json
import os
import unittest
from contextlib import chdir, redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import ai_rule
import check_rule_counts as gate
import china_max_rule
import fuck_ad_rule
import global_proxy_rule
from update_rules import update


def rules(n):
    return [f"DOMAIN,host{i}.example" for i in range(n)]


def content(n):
    return "\n".join([f"# Total rules: {n}", *rules(n), ""])


def fetch(url):
    if url.endswith(".yaml"):
        return ["payload:", *["  - " + line for line in rules(10)]]
    return rules(10) + rules(1)  # duplicate within and across inputs


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.enterContext(redirect_stdout(io.StringIO()))
        self.enterContext(patch.dict(os.environ, {"GITHUB_EVENT_NAME": "schedule", "APPROVED_COUNTS": ""}))
        self.enterContext(chdir(self.enterContext(TemporaryDirectory())))
        Path("lists").mkdir()
        Path("actions").mkdir()
        self.baseline = {}
        self.fetchers = {}
        readme = []
        for label, module in gate.GENERATORS.items():
            self.fetchers[label] = self.enterContext(patch.object(module, "fetch_lines_from_url", side_effect=fetch))
            self.baseline[label] = dict.fromkeys(module.RULE_URLS, 10)
            Path(module.OUTPUT_FILES[0]).write_text(content(10))
            readme.extend(f"{label}{suffix}**10**" for suffix in gate.SUFFIXES)
        Path("README.md").write_text("\n".join(readme))
        gate.COUNTS.write_text(json.dumps(self.baseline))
        self.originals = {p: p.read_bytes() for p in Path(".").rglob("*") if p.is_file()}

    def assert_unchanged(self):
        for path, data in self.originals.items():
            self.assertEqual(path.read_bytes(), data, str(path))

    def test_empty_mixed_or_unavailable_source_stops_batch_before_writes(self):
        for label, module in gate.GENERATORS.items():
            bad = module.RULE_URLS[-1]
            for response in (["# empty"], rules(10) + ["ERROR,try again"], OSError("connection lost")):
                def selective_fetch(url):
                    if url != bad:
                        return fetch(url)
                    if isinstance(response, OSError):
                        raise response
                    return response

                with self.subTest(label=label, response=response):
                    self.fetchers[label].side_effect = selective_fetch
                    with self.assertRaises(ValueError) as caught:
                        update()
                    self.assertIn(bad, str(caught.exception))
                    self.assert_unchanged()
                    self.fetchers[label].side_effect = fetch

    def test_all_excluded_ad_source_cannot_hide_behind_other_source(self):
        bad = fuck_ad_rule.RULE_URLS[1]
        self.fetchers["FuckAd"].side_effect = lambda url: (
            ["#TOTAL_LINES=1", "DOMAIN-SUFFIX,dns.jd.com"] if url == bad else fetch(url))
        with self.assertRaisesRegex(ValueError, "after exclusions"):
            update()
        self.assert_unchanged()

    def test_full_overlap_is_valid_and_dola_stays_first(self):
        update()
        ai = Path(ai_rule.OUTPUT_FILES[0]).read_text()
        local = ai_rule.DOLA_RULES
        self.assertEqual(ai.splitlines()[5:5 + len(local)], local)
        total = 10 + len(local)
        self.assertEqual(gate.count_rules(ai), total)
        self.assertEqual(Path("README.md").read_text().count(f"**{total}**"), 3)
        self.assertEqual(gate.load_counts(gate.COUNTS.read_text()), self.baseline)
        for module in (china_max_rule, global_proxy_rule, fuck_ad_rule):
            self.assertEqual(gate.count_rules(Path(module.OUTPUT_FILES[0]).read_text()), 10)

    def test_truncated_source_blocked_even_with_unchanged_union_and_list_approval(self):
        url = china_max_rule.RULE_URLS[0]
        self.fetchers["ChinaMax"].side_effect = lambda u: rules(3) if u == url else fetch(u)
        os.environ.update(GITHUB_EVENT_NAME="workflow_dispatch", APPROVED_COUNTS="ChinaMax=10")
        with self.assertRaisesRegex(ValueError, "ChinaMax/Alibaba.list=3"):
            update()
        self.assert_unchanged()
        os.environ["APPROVED_COUNTS"] = "ChinaMax/Alibaba.list=4"
        with self.assertRaisesRegex(ValueError, "reviewed count"):
            update()
        self.assert_unchanged()
        os.environ["APPROVED_COUNTS"] = "ChinaMax/Alibaba.list=3"
        update()
        self.assertEqual(gate.load_counts(gate.COUNTS.read_text())["ChinaMax"][url], 3)

    def test_recheck_uses_latest_main_after_rebase(self):
        update()
        self.baseline["GlobalProxy"][global_proxy_rule.RULE_URLS[0]] = 15

        def git(command, spec):
            self.assertEqual(command, "show")
            self.assertTrue(spec.startswith("origin/main:"))
            return json.dumps(self.baseline) if spec.endswith(str(gate.COUNTS)) else content(10)

        errors = io.StringIO()
        with patch.object(gate, "git", git), redirect_stderr(errors), self.assertRaises(SystemExit):
            gate.main()
        self.assertIn("GlobalProxy/GitHub.list=10", errors.getvalue())

    def test_manifest_cannot_silently_reset_or_skip_a_source(self):
        for invalid in (0, True, "10", None):
            self.baseline["AI"][ai_rule.RULE_URLS[0]] = invalid
            with self.assertRaises(ValueError):
                gate.load_counts(json.dumps(self.baseline))
        del self.baseline["AI"][ai_rule.RULE_URLS[0]]
        with self.assertRaises(ValueError):
            gate.load_counts(json.dumps(self.baseline))

    def test_threshold_small_sources_and_manual_approval_scope(self):
        url = ai_rule.RULE_URLS[1]
        key = gate.source_key("AI", url)
        for before, after in ((2, 1), (100, 91), (100, 110)):
            gate.verify_sources("AI", {url: before}, {url: after}, {})
        for after in (90, 0):
            with self.assertRaises(ValueError):
                gate.verify_sources("AI", {url: 100}, {url: after}, {"AI": after})
        for raw, event in ((f"{key}=90", "schedule"), (f"{key}=90", "push"),
                           (f"{key}=90,{key}=91", "workflow_dispatch"), ("AI/unknown=12", "workflow_dispatch")):
            with self.assertRaises(ValueError):
                gate.parse_approvals(raw, event)

    def test_bytedance_reviewed_baseline_recovery(self):
        # On 2026-12-26 the feed temporarily rose from 27 to 1069;
        # the verified 27-rule baseline is restored by an explicit maintenance commit.
        url = next(url for url in china_max_rule.RULE_URLS if url.endswith("/ByteDance.list"))
        key = gate.source_key("ChinaMax", url)
        with self.assertRaisesRegex(ValueError, "source drop"):
            gate.verify_sources("ChinaMax", {url: 1069}, {url: 27}, {})
        reviewed = gate.parse_approvals(f"{key}=27", "workflow_dispatch")
        gate.verify_sources("ChinaMax", {url: 1069}, {url: 27}, reviewed)
        gate.verify_sources("ChinaMax", {url: 27}, {url: 27}, {})
        gate.verify_sources("ChinaMax", {url: 27}, {url: 26}, {})
        with self.assertRaisesRegex(ValueError, "source drop"):
            gate.verify_sources("ChinaMax", {url: 27}, {url: 21}, {})

    def test_matching_totals_cannot_hide_bad_rules_or_duplicates(self):
        for bad in ("error,try later", "DOMAIN,", "DOMAIN,a..b", "IP-CIDR6,1.2.3.4/32", rules(1)[0]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                gate.verify("AI", content(10), content(2).replace(rules(2)[1], bad),
                            Path("README.md").read_text().replace("**10**", "**2**"), {"AI": 2})


if __name__ == "__main__":
    unittest.main()
