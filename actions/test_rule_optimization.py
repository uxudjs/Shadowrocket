"""Offline regression for uniform-policy list minimization and narrow exceptions."""
import unittest
from pathlib import Path
from rule_sources import compact_domain_rules, render
from fuck_ad_rule import keep_rule, SAFETY_EXCLUSIONS

ROOT = Path(__file__).resolve().parent.parent

class OptimizationTest(unittest.TestCase):
    def test_parent_suffix_removes_only_covered_domain_rules(self):
        rules = ["DOMAIN-SUFFIX,example.com", "DOMAIN-SUFFIX,a.example.com",
                 "DOMAIN,example.com", "DOMAIN,b.a.example.com",
                 "DOMAIN,notexample.com", "DOMAIN-SUFFIX,example.com.invalid",
                 "DOMAIN-KEYWORD,example", "IP-CIDR,192.0.2.0/24",
                 "IP-ASN,64500", "USER-AGENT,example*",
                 "DOMAIN-SUFFIX,Example.COM."]
        after = compact_domain_rules(rules)
        self.assertEqual(after, [rules[i] for i in (0,4,5,6,7,8,9,10)])
        self.assertEqual(compact_domain_rules(after), after)

    def test_does_not_generalize_from_sibling_domains(self):
        rules = ["DOMAIN,a.example.com", "DOMAIN,b.example.com",
                 "DOMAIN-SUFFIX,ad.example.com", "DOMAIN,example.com"]
        self.assertEqual(compact_domain_rules(rules), rules)

    def test_source_counts_before_compaction(self):
        src = {"source-a": {"DOMAIN-SUFFIX,example.com", "DOMAIN,a.example.com"},
               "source-b": {"DOMAIN-SUFFIX,sub.example.com", "DOMAIN,b.example.com"}}
        out, counts = render(src, "test", compact=True)
        self.assertEqual(counts, {"source-a": 2, "source-b": 2})
        self.assertIn("# Total rules: 1", out)
        self.assertIn("DOMAIN-SUFFIX,example.com", out)
        self.assertNotIn("sub.example.com", out)

    def test_explicit_order_remains_unchanged(self):
        order = ["DOMAIN,a.example.com", "DOMAIN-SUFFIX,example.com"]
        out,_ = render({"source": set(order)}, "test", lines=order, compact=True)
        self.assertEqual(out.splitlines()[-2:], order)

    def test_safebrowsing_exact_exclusions(self):
        for host in SAFETY_EXCLUSIONS:
            self.assertFalse(keep_rule("DOMAIN-SUFFIX,"+host))
            self.assertFalse(keep_rule("domain, "+host.upper()+"."))
        self.assertTrue(keep_rule("DOMAIN-SUFFIX,adservice.google.com"))
        self.assertTrue(keep_rule("DOMAIN,ads.safebrowsing.urlsec.qq.com"))

    def test_module_safety_and_unique_bilibili_names(self):
        ad = (ROOT/"modules/fuck_apps_ad_sr.sgmodule").read_text()
        apple = (ROOT/"modules/apple_block_sr.sgmodule").read_text()
        self.assertNotIn("DOMAIN-WILDCARD,ad*.*.*,REJECT", ad)
        self.assertNotIn("DOMAIN-KEYWORD,usage,REJECT", ad)
        self.assertIn("DOMAIN-WILDCARD,ad.*,REJECT", ad)
        self.assertIn("DOMAIN,adcdownload.apple.com,DIRECT", ad)
        self.assertNotIn("newredirectconfirmcgi", ad)
        self.assertNotIn("weixin110.qq.com", ad)
        self.assertNotIn("safebrowsing.", apple)
        ip = [line for line in ad.splitlines() if line.startswith("IP-CIDR,")]
        self.assertEqual(len(ip), 16)
        self.assertTrue(all(line.endswith(",REJECT,no-resolve") for line in ip))
        scripts = [line.split("=",1)[0].strip() for line in ad.splitlines()
                   if line.startswith("bilibili.ads.")]
        self.assertEqual(len(scripts), 7)
        self.assertEqual(len(set(scripts)), 7)

if __name__ == "__main__":
    unittest.main()
